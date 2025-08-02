#!/usr/bin/env python3
"""
Comprehensive Authentication System Test Suite
Tests all authentication functionality including security measures
"""

import asyncio
import requests
import json
import time
from datetime import datetime
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class AuthSystemTester:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.api_base = f"{base_url}/api/v1/auth"
        self.test_results = []
        
    def log_test(self, test_name, success, message=""):
        """Log test result"""
        status = "PASS" if success else "FAIL"
        timestamp = datetime.now().strftime("%H:%M:%S")
        result = f"[{timestamp}] {status}: {test_name}"
        if message:
            result += f" - {message}"
        print(result)
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message,
            "timestamp": timestamp
        })
    
    def test_password_validation(self):
        """Test password strength validation"""
        print("\n=== Testing Password Validation ===")
        
        test_cases = [
            ("weak123", False, "Should reject weak password"),
            ("StrongP@ss123", True, "Should accept strong password"),
            ("12345678", False, "Should reject common password"),
            ("NoSpecial123", False, "Should reject password without special chars"),
            ("noUPPER@123", False, "Should reject password without uppercase"),
            ("NOLOWER@123", False, "Should reject password without lowercase"),
            ("NoDigits@", False, "Should reject password without digits"),
        ]
        
        for password, should_pass, description in test_cases:
            try:
                payload = {
                    "email": "test@example.com",
                    "password": password,
                    "preferred_sizes": "8,8.5,9",
                    "min_discount": 30
                }
                response = requests.post(f"{self.api_base}/register", json=payload)
                
                if should_pass:
                    success = response.status_code in [200, 400]  # 400 might be "email exists"
                else:
                    success = response.status_code == 422  # Validation error
                
                self.log_test(f"Password validation: {password}", success, description)
                
            except Exception as e:
                self.log_test(f"Password validation: {password}", False, f"Error: {e}")
    
    def test_user_registration(self):
        """Test user registration flow"""
        print("\n=== Testing User Registration ===")
        
        # Generate unique email for testing
        test_email = f"test_{int(time.time())}@example.com"
        
        payload = {
            "email": test_email,
            "password": "TestPass123!",
            "preferred_sizes": "8,8.5,9",
            "min_discount": 30
        }
        
        try:
            response = requests.post(f"{self.api_base}/register", json=payload)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                success = "access_token" in data and "token_type" in data
                self.log_test("User registration", success, "User registered and token received")
                return data.get("access_token")
            else:
                self.log_test("User registration", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("User registration", False, f"Error: {e}")
        
        return None
    
    def test_user_login(self, email=None):
        """Test user login flow"""
        print("\n=== Testing User Login ===")
        
        if not email:
            # Try with a test user
            email = f"test_{int(time.time())}@example.com"
            # First register the user
            reg_payload = {
                "email": email,
                "password": "TestPass123!",
                "preferred_sizes": "8,8.5,9",
                "min_discount": 30
            }
            requests.post(f"{self.api_base}/register", json=reg_payload)
        
        # Test login
        login_payload = {
            "email": email,
            "password": "TestPass123!"
        }
        
        try:
            response = requests.post(f"{self.api_base}/login", json=login_payload)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                success = "access_token" in data and "token_type" in data
                self.log_test("User login", success, "Login successful and token received")
                return data.get("access_token")
            else:
                self.log_test("User login", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("User login", False, f"Error: {e}")
        
        return None
    
    def test_protected_endpoint(self, token):
        """Test accessing protected endpoint"""
        print("\n=== Testing Protected Endpoint Access ===")
        
        if not token:
            self.log_test("Protected endpoint access", False, "No token available")
            return
        
        headers = {"Authorization": f"Bearer {token}"}
        
        try:
            response = requests.get(f"{self.api_base}/me", headers=headers)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                success = "email" in data and "id" in data
                self.log_test("Protected endpoint access", success, "Profile data retrieved")
            else:
                self.log_test("Protected endpoint access", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("Protected endpoint access", False, f"Error: {e}")
    
    def test_profile_update(self, token):
        """Test profile update functionality"""
        print("\n=== Testing Profile Update ===")
        
        if not token:
            self.log_test("Profile update", False, "No token available")
            return
        
        headers = {"Authorization": f"Bearer {token}"}
        update_payload = {
            "preferred_sizes": "7,7.5,8",
            "min_discount": 25,
            "email_notifications": True,
            "push_notifications": False
        }
        
        try:
            response = requests.put(f"{self.api_base}/profile", json=update_payload, headers=headers)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                success = (data.get("preferred_sizes") == "7,7.5,8" and 
                          data.get("min_discount") == 25)
                self.log_test("Profile update", success, "Profile updated successfully")
            else:
                self.log_test("Profile update", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("Profile update", False, f"Error: {e}")
    
    def test_password_reset_flow(self):
        """Test password reset functionality"""
        print("\n=== Testing Password Reset Flow ===")
        
        # Create a test user first
        test_email = f"reset_test_{int(time.time())}@example.com"
        reg_payload = {
            "email": test_email,
            "password": "OldPass123!",
            "preferred_sizes": "8,8.5,9",
            "min_discount": 30
        }
        
        try:
            # Register user
            reg_response = requests.post(f"{self.api_base}/register", json=reg_payload)
            if reg_response.status_code != 200:
                self.log_test("Password reset - user creation", False, "Failed to create test user")
                return
            
            # Request password reset
            reset_request = {"email": test_email}
            reset_response = requests.post(f"{self.api_base}/password-reset-request", json=reset_request)
            success = reset_response.status_code == 200
            
            if success:
                data = reset_response.json()
                reset_token = data.get("reset_token")  # In production, this would be sent via email
                
                if reset_token:
                    # Test password reset
                    new_password = "NewPass123!"
                    reset_data = {
                        "token": reset_token,
                        "new_password": new_password
                    }
                    
                    final_response = requests.post(f"{self.api_base}/password-reset", json=reset_data)
                    success = final_response.status_code == 200
                    
                    if success:
                        # Try logging in with new password
                        login_payload = {"email": test_email, "password": new_password}
                        login_response = requests.post(f"{self.api_base}/login", json=login_payload)
                        success = login_response.status_code == 200
                        
                        self.log_test("Password reset flow", success, "Password reset and login with new password successful")
                    else:
                        self.log_test("Password reset flow", False, "Password reset failed")
                else:
                    self.log_test("Password reset flow", False, "No reset token received")
            else:
                self.log_test("Password reset flow", False, "Password reset request failed")
                
        except Exception as e:
            self.log_test("Password reset flow", False, f"Error: {e}")
    
    def test_rate_limiting(self):
        """Test rate limiting on authentication endpoints"""
        print("\n=== Testing Rate Limiting ===")
        
        # Test registration rate limiting (3 requests per 15 minutes)
        test_email_base = f"rate_test_{int(time.time())}"
        
        try:
            failed_attempts = 0
            for i in range(5):  # Try 5 registrations
                payload = {
                    "email": f"{test_email_base}_{i}@example.com",
                    "password": "TestPass123!",
                    "preferred_sizes": "8,8.5,9",
                    "min_discount": 30
                }
                response = requests.post(f"{self.api_base}/register", json=payload)
                
                if response.status_code == 429:  # Rate limited
                    failed_attempts += 1
            
            # Should be rate limited after 3 attempts
            success = failed_attempts >= 2
            self.log_test("Rate limiting - registration", success, 
                         f"Rate limiting working: {failed_attempts} requests blocked")
            
        except Exception as e:
            self.log_test("Rate limiting - registration", False, f"Error: {e}")
    
    def test_invalid_token(self):
        """Test behavior with invalid tokens"""
        print("\n=== Testing Invalid Token Handling ===")
        
        invalid_tokens = [
            ("invalid_token", "Invalid format"),
            ("eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.invalid.signature", "Invalid JWT"),
            ("", "Empty token")
        ]
        
        for token, description in invalid_tokens:
            try:
                headers = {"Authorization": f"Bearer {token}"} if token else {}
                response = requests.get(f"{self.api_base}/me", headers=headers)
                success = response.status_code == 401  # Unauthorized
                
                self.log_test(f"Invalid token handling - {description}", success, 
                             f"Correctly rejected with status {response.status_code}")
                
            except Exception as e:
                self.log_test(f"Invalid token handling - {description}", False, f"Error: {e}")
    
    def test_input_validation(self):
        """Test input validation"""
        print("\n=== Testing Input Validation ===")
        
        test_cases = [
            ("invalid_email", "Should reject invalid email format"),
            ("test@example.com' OR '1'='1", "Should handle SQL injection attempt"),
            ("test@example.com", "Should accept valid email")
        ]
        
        for email, description in test_cases:
            try:
                payload = {
                    "email": email,
                    "password": "TestPass123!",
                    "preferred_sizes": "8,8.5,9",
                    "min_discount": 30
                }
                response = requests.post(f"{self.api_base}/register", json=payload)
                
                if email == "test@example.com":
                    success = response.status_code in [200, 400]  # Valid format
                else:
                    success = response.status_code == 422  # Validation error
                
                self.log_test(f"Input validation - {email}", success, description)
                
            except Exception as e:
                self.log_test(f"Input validation - {email}", False, f"Error: {e}")
    
    def test_auth_status_endpoint(self):
        """Test authentication service status endpoint"""
        print("\n=== Testing Auth Status Endpoint ===")
        
        try:
            response = requests.get(f"{self.api_base}/status")
            success = response.status_code == 200
            
            if success:
                data = response.json()
                success = ("status" in data and 
                          "service" in data and 
                          "registered_users" in data)
                self.log_test("Auth status endpoint", success, "Status endpoint working")
            else:
                self.log_test("Auth status endpoint", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("Auth status endpoint", False, f"Error: {e}")
    
    def run_comprehensive_test(self):
        """Run all authentication tests"""
        print("🚀 Starting Comprehensive Authentication System Test")
        print("=" * 60)
        
        start_time = time.time()
        
        # Test password validation
        self.test_password_validation()
        
        # Test user registration and get token
        token = self.test_user_registration()
        
        # Test user login
        if not token:
            token = self.test_user_login()
        
        # Test protected endpoint access
        self.test_protected_endpoint(token)
        
        # Test profile update
        self.test_profile_update(token)
        
        # Test password reset flow
        self.test_password_reset_flow()
        
        # Test rate limiting
        self.test_rate_limiting()
        
        # Test invalid token handling
        self.test_invalid_token()
        
        # Test input validation
        self.test_input_validation()
        
        # Test status endpoint
        self.test_auth_status_endpoint()
        
        # Summary
        end_time = time.time()
        duration = end_time - start_time
        
        passed = sum(1 for result in self.test_results if result["success"])
        total = len(self.test_results)
        
        print("\n🏁 Test Summary")
        print("=" * 60)
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        print(f"Duration: {duration:.2f} seconds")
        
        if passed == total:
            print("\n🎉 All tests passed! Authentication system is working correctly.")
        else:
            print(f"\n⚠️  {total - passed} test(s) failed. Please review the issues above.")
        
        return passed == total

def main():
    """Main test runner"""
    print("🔐 MaxFinder Authentication System Test Suite")
    print("=" * 60)
    
    # Check if API is running
    try:
        response = requests.get("http://localhost:8000/api/v1/auth/status", timeout=5)
        if response.status_code != 200:
            print("❌ API is not responding correctly. Please ensure the backend is running.")
            return False
    except requests.exceptions.RequestException:
        print("❌ Cannot connect to API at http://localhost:8000")
        print("Please ensure the FastAPI backend is running with:")
        print("  cd backend && python -m uvicorn main:app --reload")
        return False
    
    print("✅ API connection successful. Starting tests...\n")
    
    # Run tests
    tester = AuthSystemTester()
    return tester.run_comprehensive_test()

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)