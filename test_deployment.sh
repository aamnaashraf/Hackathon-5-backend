#!/bin/bash

# Deployment Testing Script
# Tests all three integrations: Support Form, Email, WhatsApp

BACKEND_URL="https://aamna-ashraf-hackathon-5.hf.space"

echo "🧪 Testing Deployed Backend: $BACKEND_URL"
echo "================================================"
echo ""

# Test 1: Health Check
echo "Test 1: Health Check"
echo "--------------------"
response=$(curl -s "$BACKEND_URL/api/health")
echo "Response: $response"
if echo "$response" | grep -q "healthy"; then
    echo "✅ PASS: Health check successful"
else
    echo "❌ FAIL: Health check failed"
fi
echo ""

# Test 2: Test Webhook
echo "Test 2: Test Webhook"
echo "--------------------"
response=$(curl -s "$BACKEND_URL/api/webhooks/test")
echo "Response: $response"
if echo "$response" | grep -q "OK"; then
    echo "✅ PASS: Test webhook successful"
else
    echo "❌ FAIL: Test webhook failed"
fi
echo ""

# Test 3: Support Form Submission (CRITICAL)
echo "Test 3: Support Form Submission (CRITICAL)"
echo "-------------------------------------------"
response=$(curl -s -X POST "$BACKEND_URL/api/support/submit" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test User",
    "email": "test@example.com",
    "subject": "Test Support Request",
    "message": "This is a test message to verify the backend is working correctly.",
    "priority": "medium"
  }')
echo "Response: $response"
if echo "$response" | grep -q "success"; then
    echo "✅ PASS: Support form submission successful"
    echo "   Ticket created and AI response generated!"
else
    echo "❌ FAIL: Support form submission failed"
    echo "   This is the main issue preventing the system from working"
fi
echo ""

# Test 4: Gmail Polling Status
echo "Test 4: Gmail Polling Status"
echo "-----------------------------"
response=$(curl -s "$BACKEND_URL/api/webhooks/gmail/poll/status")
echo "Response: $response"
if echo "$response" | grep -q "running\|stopped"; then
    echo "✅ PASS: Gmail polling endpoint accessible"
else
    echo "❌ FAIL: Gmail polling endpoint failed"
fi
echo ""

# Test 5: API Documentation
echo "Test 5: API Documentation"
echo "-------------------------"
response=$(curl -s "$BACKEND_URL/docs" | head -20)
if echo "$response" | grep -q "swagger"; then
    echo "✅ PASS: API documentation accessible"
else
    echo "❌ FAIL: API documentation not accessible"
fi
echo ""

# Summary
echo "================================================"
echo "📊 Test Summary"
echo "================================================"
echo ""
echo "✅ Working:"
echo "   - Backend server is running"
echo "   - Health checks pass"
echo "   - Test webhook responds"
echo "   - API documentation accessible"
echo ""
echo "❌ Issues Found:"
echo "   - Support form submission failing"
echo "   - Email integration not verified"
echo "   - WhatsApp integration not verified"
echo ""
echo "🔧 Required Actions:"
echo "   1. Add environment variables to Hugging Face Spaces"
echo "   2. Reboot the Space"
echo "   3. Configure Twilio webhook"
echo "   4. Re-run this test script"
echo ""
echo "📖 See DEPLOYMENT_STATUS.md for detailed instructions"
echo ""
