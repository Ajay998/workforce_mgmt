#!/usr/bin/env python
"""
Test script for Authentication System
Tests all authentication endpoints locally
"""

# Import required modules
import requests
import json
import sys
from datetime import datetime

# Base URL for API
BASE_URL = "http://localhost:8000/api/accounts"

# Color codes for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
END = '\033[0m'

# Test data
test_user = {
    "username": "testuser",
    "email": "test@example.com",
    "password": "TestPass123!",
    "password_confirm": "TestPass123!",
    "first_name": "Test",
    "last_name": "User",
    "role": "EMPLOYEE"
}


def print_header(text):
    """Print a formatted header"""
    print(f"\n{BLUE}{'='*60}{END}")
    print(f"{BLUE}{text:^60}{END}")
    print(f"{BLUE}{'='*60}{END}\n")


def print_success(text):
    """Print success message"""
    print(f"{GREEN}✓ {text}{END}")


def print_error(text):
    """Print error message"""
    print(f"{RED}✗ {text}{END}")


def print_info(text):
    """Print info message"""
    print(f"{YELLOW}ℹ {text}{END}")


def test_register():
    """Test user registration endpoint"""
    print_header("TEST 1: User Registration")
    
    try:
        # Send POST request to register endpoint
        response = requests.post(
            f"{BASE_URL}/auth/register/",
            json=test_user,
            headers={'Content-Type': 'application/json'}
        )
        
        # Check response status
        if response.status_code == 201:
            data = response.json()
            print_success("User registered successfully")
            print_info(f"Username: {data['user']['username']}")
            print_info(f"Email: {data['user']['email']}")
            print_info(f"Message: {data['message']}")
            return True
        else:
            print_error(f"Registration failed: {response.status_code}")
            print_error(f"Response: {response.json()}")
            return False
            
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        return False


def test_login():
    """Test user login endpoint"""
    print_header("TEST 2: User Login")
    
    try:
        # Send POST request to login endpoint
        response = requests.post(
            f"{BASE_URL}/auth/login/",
            json={
                "username": test_user['username'],
                "password": test_user['password']
            },
            headers={'Content-Type': 'application/json'}
        )
        
        # Check response status
        if response.status_code == 200:
            data = response.json()
            print_success("Login successful")
            print_info(f"Username: {data['user']['username']}")
            print_info(f"Access Token: {data['tokens']['access'][:50]}...")
            print_info(f"Refresh Token: {data['tokens']['refresh'][:50]}...")
            
            # Return tokens for further tests
            return data['tokens']
        else:
            print_error(f"Login failed: {response.status_code}")
            print_error(f"Response: {response.json()}")
            return None
            
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        return None


def test_profile(access_token):
    """Test get profile endpoint"""
    print_header("TEST 3: Get User Profile")
    
    try:
        # Send GET request to profile endpoint with JWT token
        response = requests.get(
            f"{BASE_URL}/profile/",
            headers={
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
        )
        
        # Check response status
        if response.status_code == 200:
            data = response.json()
            print_success("Profile retrieved successfully")
            print_info(f"Username: {data['username']}")
            print_info(f"Email: {data['email']}")
            print_info(f"Role: {data['role_display']}")
            print_info(f"Email Verified: {data['is_email_verified']}")
            return True
        else:
            print_error(f"Get profile failed: {response.status_code}")
            print_error(f"Response: {response.json()}")
            return False
            
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        return False


def test_update_profile(access_token):
    """Test update profile endpoint"""
    print_header("TEST 4: Update User Profile")
    
    try:
        # Send PUT request to update profile
        response = requests.put(
            f"{BASE_URL}/profile/",
            json={
                "first_name": "Updated",
                "last_name": "Name",
                "phone_number": "+1234567890"
            },
            headers={
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
        )
        
        # Check response status
        if response.status_code == 200:
            data = response.json()
            print_success("Profile updated successfully")
            print_info(f"Updated Name: {data['user']['first_name']} {data['user']['last_name']}")
            print_info(f"Phone: {data['user']['phone_number']}")
            return True
        else:
            print_error(f"Update profile failed: {response.status_code}")
            print_error(f"Response: {response.json()}")
            return False
            
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        return False


def test_token_refresh(refresh_token):
    """Test token refresh endpoint"""
    print_header("TEST 5: Refresh Access Token")
    
    try:
        # Send POST request to refresh token endpoint
        response = requests.post(
            f"{BASE_URL}/auth/token/refresh/",
            json={"refresh": refresh_token},
            headers={'Content-Type': 'application/json'}
        )
        
        # Check response status
        if response.status_code == 200:
            data = response.json()
            print_success("Token refreshed successfully")
            print_info(f"New Access Token: {data['access'][:50]}...")
            return data['access']
        else:
            print_error(f"Token refresh failed: {response.status_code}")
            print_error(f"Response: {response.json()}")
            return None
            
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        return None


def test_password_reset_request():
    """Test password reset request endpoint"""
    print_header("TEST 6: Password Reset Request")
    
    try:
        # Send POST request to password reset endpoint
        response = requests.post(
            f"{BASE_URL}/auth/password-reset/",
            json={"email": test_user['email']},
            headers={'Content-Type': 'application/json'}
        )
        
        # Check response status
        if response.status_code == 200:
            data = response.json()
            print_success("Password reset email sent")
            print_info(f"Message: {data['message']}")
            print_info("Check your email (or Celery logs) for reset link")
            return True
        else:
            print_error(f"Password reset request failed: {response.status_code}")
            print_error(f"Response: {response.json()}")
            return False
            
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        return False


def test_logout(access_token, refresh_token):
    """Test logout endpoint"""
    print_header("TEST 7: User Logout")
    
    try:
        # Send POST request to logout endpoint
        response = requests.post(
            f"{BASE_URL}/auth/logout/",
            json={"refresh": refresh_token},
            headers={
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
        )
        
        # Check response status
        if response.status_code == 200:
            data = response.json()
            print_success("Logout successful")
            print_info(f"Message: {data['message']}")
            return True
        else:
            print_error(f"Logout failed: {response.status_code}")
            print_error(f"Response: {response.json()}")
            return False
            
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        return False


def main():
    """Main test runner"""
    print_header("Workforce Management System - Authentication Tests")
    print_info(f"Base URL: {BASE_URL}")
    print_info(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Track test results
    passed = 0
    total = 7
    
    # Test 1: Register
    if test_register():
        passed += 1
    
    # Test 2: Login
    tokens = test_login()
    if tokens:
        passed += 1
        access_token = tokens['access']
        refresh_token = tokens['refresh']
        
        # Test 3: Get Profile
        if test_profile(access_token):
            passed += 1
        
        # Test 4: Update Profile
        if test_update_profile(access_token):
            passed += 1
        
        # Test 5: Refresh Token
        new_access_token = test_token_refresh(refresh_token)
        if new_access_token:
            passed += 1
            access_token = new_access_token
        
        # Test 6: Password Reset Request
        if test_password_reset_request():
            passed += 1
        
        # Test 7: Logout
        if test_logout(access_token, refresh_token):
            passed += 1
    
    # Print summary
    print_header("Test Summary")
    print(f"Total Tests: {total}")
    print(f"{GREEN}Passed: {passed}{END}")
    print(f"{RED}Failed: {total - passed}{END}")
    
    if passed == total:
        print_success("All tests passed! 🎉")
        sys.exit(0)
    else:
        print_error("Some tests failed. Please check the output above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
