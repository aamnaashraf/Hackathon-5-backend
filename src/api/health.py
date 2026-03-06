"""
Health Check Endpoints
System health and readiness checks
"""

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from src.database.connection import get_db_session, get_db_manager
# Use simplified config by default for local development
# This allows switching between configurations without code changes
import os
if os.getenv('USE_SIMPLE_CONFIG', 'true').lower() == 'true':
    from src.config_simple import get_settings
else:
    from src.config import get_settings

router = APIRouter()
settings = get_settings()


@router.get("/health")
async def health_check():
    """
    Basic health check
    Returns 200 if service is running
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "environment": settings.app_env
    }


@router.get("/health/ready")
async def readiness_check(session: AsyncSession = Depends(get_db_session)):
    """
    Readiness check - verifies all dependencies
    Returns 200 if service is ready to accept traffic
    """
    checks = {
        "database": False,
        "redis": False,  # TODO: Implement Redis check
        "kafka": False,  # TODO: Implement Kafka check
    }

    # Check database
    try:
        db = get_db_manager()
        checks["database"] = await db.health_check()
    except Exception as e:
        checks["database"] = False

    # Overall status
    all_healthy = all(checks.values())
    status_code = status.HTTP_200_OK if all_healthy else status.HTTP_503_SERVICE_UNAVAILABLE

    return JSONResponse(
        status_code=status_code,
        content={
            "status": "ready" if all_healthy else "not_ready",
            "timestamp": datetime.utcnow().isoformat(),
            "checks": checks
        }
    )


@router.get("/health/live")
async def liveness_check():
    """
    Liveness check - verifies service is alive
    Returns 200 if service should not be restarted
    """
    return {
        "status": "alive",
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/health/debug")
async def debug_config():
    """
    Debug endpoint to check configuration
    """
    return {
        "app_env": settings.app_env,
        "use_groq": settings.use_groq,
        "openai_model": settings.openai_model,
        "has_openai_key": bool(settings.openai_api_key),
        "openai_key_prefix": settings.openai_api_key[:10] if settings.openai_api_key else "none",
        "database_url": settings.database_url,
        "enable_email_polling": settings.enable_email_polling,
        "env_vars": {
            "APP_ENV": os.getenv("APP_ENV"),
            "USE_GROQ": os.getenv("USE_GROQ"),
            "OPENAI_MODEL": os.getenv("OPENAI_MODEL"),
            "USE_SIMPLE_CONFIG": os.getenv("USE_SIMPLE_CONFIG"),
            "GMAIL_REFRESH_TOKEN": "present" if os.getenv("GMAIL_REFRESH_TOKEN") else "missing",
            "GOOGLE_CLIENT_ID": "present" if os.getenv("GOOGLE_CLIENT_ID") else "missing",
            "GOOGLE_CLIENT_SECRET": "present" if os.getenv("GOOGLE_CLIENT_SECRET") else "missing",
            "TWILIO_ACCOUNT_SID": "present" if os.getenv("TWILIO_ACCOUNT_SID") else "missing",
            "TWILIO_AUTH_TOKEN": "present" if os.getenv("TWILIO_AUTH_TOKEN") else "missing",
            "TWILIO_WHATSAPP_NUMBER": os.getenv("TWILIO_WHATSAPP_NUMBER", "missing")
        }
    }


@router.get("/health/test-ai")
async def test_ai():
    """
    Test AI/Groq API connection
    """
    try:
        from openai import AsyncOpenAI

        client = AsyncOpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.groq_base_url if settings.use_groq else None
        )

        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=[{"role": "user", "content": "Say hello"}],
            max_tokens=50
        )

        return {
            "success": True,
            "response": response.choices[0].message.content,
            "model": settings.openai_model,
            "use_groq": settings.use_groq
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "error_type": type(e).__name__
        }


@router.get("/health/test-agent")
async def test_agent(session: AsyncSession = Depends(get_db_session)):
    """
    Test agent initialization and processing
    """
    try:
        from src.agent.production_agent import ProductionAgent, AgentContext
        from src.database.models import ChannelType

        # Try to create agent
        agent = ProductionAgent(session)

        # Try to process a simple message
        context = AgentContext(
            customer_id="test@example.com",
            customer_name="Test User",
            channel=ChannelType.WEB,
            message="Hello, I need help",
            subject="Test",
            conversation_history=[],
            customer_profile=None
        )

        response = await agent.process_message(context)

        return {
            "success": True,
            "response_text": response.response_text[:100],
            "sentiment": response.sentiment_score,
            "should_escalate": response.should_escalate
        }
    except Exception as e:
        import traceback
        return {
            "success": False,
            "error": str(e),
            "error_type": type(e).__name__,
            "traceback": traceback.format_exc()
        }


@router.get("/health/test-gmail")
async def test_gmail():
    """
    Test Gmail credentials loading
    """
    try:
        import os

        # Check environment variables first
        gmail_refresh_token = os.getenv('GMAIL_REFRESH_TOKEN')
        gmail_client_id = os.getenv('GOOGLE_CLIENT_ID')
        gmail_client_secret = os.getenv('GOOGLE_CLIENT_SECRET')

        env_check = {
            "has_refresh_token": bool(gmail_refresh_token),
            "refresh_token_length": len(gmail_refresh_token) if gmail_refresh_token else 0,
            "has_client_id": bool(gmail_client_id),
            "has_client_secret": bool(gmail_client_secret)
        }

        from src.services.gmail_service import GmailOAuthService

        gmail_service = GmailOAuthService()
        creds = gmail_service.load_credentials()

        if creds:
            return {
                "success": True,
                "env_check": env_check,
                "has_credentials": True,
                "has_token": bool(creds.token),
                "has_refresh_token": bool(creds.refresh_token),
                "expired": creds.expired if hasattr(creds, 'expired') else None
            }
        else:
            return {
                "success": False,
                "env_check": env_check,
                "has_credentials": False,
                "error": "No credentials found or refresh failed"
            }
    except Exception as e:
        import traceback
        return {
            "success": False,
            "error": str(e),
            "error_type": type(e).__name__,
            "traceback": traceback.format_exc()
        }


@router.get("/health/test-whatsapp")
async def test_whatsapp():
    """
    Test WhatsApp message sending
    """
    try:
        from src.services.whatsapp_service import whatsapp_service

        # Test sending a message
        result = whatsapp_service.send_message(
            to_number="whatsapp:+923001234567",  # Replace with your test number
            message="Test message from TaskFlow - WhatsApp integration is working!"
        )

        if result:
            return {
                "success": True,
                "message_sid": result.get('sid'),
                "status": result.get('status'),
                "to": result.get('to'),
                "from": result.get('from')
            }
        else:
            return {
                "success": False,
                "error": "Failed to send message - check logs"
            }
    except Exception as e:
        import traceback
        return {
            "success": False,
            "error": str(e),
            "error_type": type(e).__name__,
            "traceback": traceback.format_exc()[-500:]
        }
async def test_email_send():
    """
    Test sending an email directly
    """
    try:
        import os

        # Debug: Show what we're actually loading
        refresh_token = os.getenv('GMAIL_REFRESH_TOKEN', '')
        client_id = os.getenv('GOOGLE_CLIENT_ID', '')
        client_secret = os.getenv('GOOGLE_CLIENT_SECRET', '')

        debug_info = {
            "refresh_token_prefix": refresh_token[:20] if refresh_token else "MISSING",
            "refresh_token_length": len(refresh_token),
            "client_id_prefix": client_id[:30] if client_id else "MISSING",
            "client_secret_prefix": client_secret[:15] if client_secret else "MISSING",
        }

        from src.services.gmail_service import gmail_service

        result = gmail_service.send_email(
            to="aamnaashraf501@gmail.com",
            subject="Test Email from TaskFlow",
            body="This is a test email to verify Gmail integration is working."
        )

        return {
            "success": True,
            "message_id": result.get('id'),
            "thread_id": result.get('threadId'),
            "debug": debug_info
        }
    except Exception as e:
        import traceback
        import os

        # Include debug info in error response
        refresh_token = os.getenv('GMAIL_REFRESH_TOKEN', '')
        client_id = os.getenv('GOOGLE_CLIENT_ID', '')

        return {
            "success": False,
            "error": str(e),
            "error_type": type(e).__name__,
            "debug": {
                "refresh_token_prefix": refresh_token[:20] if refresh_token else "MISSING",
                "refresh_token_length": len(refresh_token),
                "client_id_prefix": client_id[:30] if client_id else "MISSING",
            },
            "traceback": traceback.format_exc()[-500:]  # Last 500 chars only
        }
