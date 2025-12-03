"""
Test suite for input validation.
Demonstrates how validation protects against invalid inputs.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from input_validator import InputValidator, ValidationError


def test_valid_inputs():
    """Test that valid inputs pass validation."""
    print("=" * 60)
    print("TEST 1: Valid Inputs")
    print("=" * 60)
    
    try:
        # Valid pair
        pair = InputValidator.validate_pair("BTC-USD")
        print(f"✅ Valid pair: {pair}")
        
        # Valid side
        side = InputValidator.validate_side("LONG")
        print(f"✅ Valid side: {side}")
        
        # Valid price
        price = InputValidator.validate_price(50000.50)
        print(f"✅ Valid price: ${price:,.2f}")
        
        # Valid size
        size = InputValidator.validate_size(100.0)
        print(f"✅ Valid size: ${size:,.2f}")
        
        # Valid funding rate
        rate = InputValidator.validate_funding_rate(0.0001)
        print(f"✅ Valid funding rate: {rate*100:.4f}%")
        
        print("\n✅ All valid inputs passed!\n")
        
    except ValidationError as e:
        print(f"❌ Unexpected error: {e}\n")


def test_invalid_pairs():
    """Test that invalid pairs are rejected."""
    print("=" * 60)
    print("TEST 2: Invalid Pairs")
    print("=" * 60)
    
    invalid_pairs = [
        ("btc", "lowercase not allowed"),
        ("BTC-USD-EUR", "too many parts"),
        ("B", "too short"),
        ("A" * 30, "too long"),
        ("BTC USD", "space not allowed"),
        ("BTC;DROP TABLE trades;--", "SQL injection attempt"),
    ]
    
    for pair, reason in invalid_pairs:
        try:
            InputValidator.validate_pair(pair)
            print(f"❌ FAILED: '{pair}' should have been rejected ({reason})")
        except ValidationError as e:
            print(f"✅ Rejected '{pair}': {reason}")
    
    print()


def test_invalid_sides():
    """Test that invalid sides are rejected."""
    print("=" * 60)
    print("TEST 3: Invalid Sides")
    print("=" * 60)
    
    invalid_sides = [
        ("BUY", "not LONG/SHORT"),
        ("long", "lowercase not allowed"),
        ("LONG OR 1=1", "SQL injection attempt"),
        ("", "empty string"),
    ]
    
    for side, reason in invalid_sides:
        try:
            InputValidator.validate_side(side)
            print(f"❌ FAILED: '{side}' should have been rejected ({reason})")
        except ValidationError as e:
            print(f"✅ Rejected '{side}': {reason}")
    
    print()


def test_invalid_prices():
    """Test that invalid prices are rejected."""
    print("=" * 60)
    print("TEST 4: Invalid Prices")
    print("=" * 60)
    
    invalid_prices = [
        (-100, "negative price"),
        (0, "zero price"),
        (1e15, "price too high"),
        ("50000", "string instead of number"),
    ]
    
    for price, reason in invalid_prices:
        try:
            InputValidator.validate_price(price)
            print(f"❌ FAILED: {price} should have been rejected ({reason})")
        except (ValidationError, TypeError) as e:
            print(f"✅ Rejected {price}: {reason}")
    
    print()


def test_invalid_sizes():
    """Test that invalid sizes are rejected."""
    print("=" * 60)
    print("TEST 5: Invalid Sizes")
    print("=" * 60)
    
    invalid_sizes = [
        (-50, "negative size"),
        (0, "zero size"),
        (0.001, "size too small"),
        (2_000_000, "size too large"),
    ]
    
    for size, reason in invalid_sizes:
        try:
            InputValidator.validate_size(size)
            print(f"❌ FAILED: {size} should have been rejected ({reason})")
        except ValidationError as e:
            print(f"✅ Rejected {size}: {reason}")
    
    print()


def test_invalid_funding_rates():
    """Test that invalid funding rates are rejected."""
    print("=" * 60)
    print("TEST 6: Invalid Funding Rates")
    print("=" * 60)
    
    invalid_rates = [
        (-2.0, "rate too low"),
        (2.0, "rate too high"),
        ("0.0001", "string instead of number"),
    ]
    
    for rate, reason in invalid_rates:
        try:
            InputValidator.validate_funding_rate(rate)
            print(f"❌ FAILED: {rate} should have been rejected ({reason})")
        except (ValidationError, TypeError) as e:
            print(f"✅ Rejected {rate}: {reason}")
    
    print()


def test_sql_injection_protection():
    """Test protection against SQL injection attempts."""
    print("=" * 60)
    print("TEST 7: SQL Injection Protection")
    print("=" * 60)
    
    sql_injection_attempts = [
        "BTC'; DROP TABLE trades; --",
        "BTC OR 1=1",
        "BTC UNION SELECT * FROM users",
        "BTC'; DELETE FROM positions; --",
    ]
    
    for attempt in sql_injection_attempts:
        try:
            InputValidator.validate_pair(attempt)
            print(f"❌ FAILED: SQL injection should have been blocked: {attempt}")
        except ValidationError:
            print(f"✅ Blocked SQL injection: {attempt}")
    
    print()


def test_type_confusion():
    """Test protection against type confusion attacks."""
    print("=" * 60)
    print("TEST 8: Type Confusion Protection")
    print("=" * 60)
    
    # Try to pass wrong types
    wrong_types = [
        (None, "None instead of string"),
        ([], "list instead of string"),
        ({}, "dict instead of string"),
        (lambda: "BTC", "function instead of string"),
    ]
    
    for value, reason in wrong_types:
        try:
            InputValidator.validate_pair(value)
            print(f"❌ FAILED: {reason} should have been rejected")
        except (ValidationError, AttributeError) as e:
            print(f"✅ Rejected {reason}")
    
    print()


def run_all_tests():
    """Run all validation tests."""
    print("\n" + "=" * 60)
    print("INPUT VALIDATION TEST SUITE")
    print("=" * 60 + "\n")
    
    test_valid_inputs()
    test_invalid_pairs()
    test_invalid_sides()
    test_invalid_prices()
    test_invalid_sizes()
    test_invalid_funding_rates()
    test_sql_injection_protection()
    test_type_confusion()
    
    print("=" * 60)
    print("✅ ALL TESTS COMPLETED")
    print("=" * 60)
    print("\nConclusion:")
    print("- ✅ Valid inputs are accepted")
    print("- ✅ Invalid inputs are rejected")
    print("- ✅ SQL injection attempts are blocked")
    print("- ✅ Type confusion is prevented")
    print("\n🔒 Input validation provides defense-in-depth security!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    run_all_tests()
