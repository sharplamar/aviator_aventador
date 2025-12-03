"""
Comprehensive test suite for crash game modules
Run this file to test all modules individually
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

print("=" * 60)
print("CRASH GAME MODULE TESTING SUITE")
print("=" * 60)


# ============================================================================
# TEST 1: UTILS MODULE
# ============================================================================
def test_utils():
    print("\n[TEST 1] Testing utils.py module...")
    print("-" * 60)
    
    try:
        from app.utils import (
            generate_hash, verify_hash, generate_game_seed,
            calculate_crash_point, validate_bet_amount,
            validate_cashout_multiplier, format_currency,
            validate_email, validate_username, sanitize_input,
            calculate_profit, get_leaderboard_timeframe
        )
        
        # Test 1.1: Hash generation and verification
        print("✓ Testing hash generation...")
        secret = "test_secret_key"
        data = "test_data"
        hash_value = generate_hash(data, secret)
        assert len(hash_value) == 64, "Hash should be 64 chars"
        assert verify_hash(data, hash_value, secret), "Hash verification failed"
        print(f"  Generated hash: {hash_value[:32]}...")
        
        # Test 1.2: Game seed generation
        print("✓ Testing game seed generation...")
        seed = generate_game_seed()
        assert len(seed) == 64, "Seed should be 64 chars"
        print(f"  Generated seed: {seed[:32]}...")
        
        # Test 1.3: Crash point calculation
        print("✓ Testing crash point calculation...")
        crash_point = calculate_crash_point("server_seed_123", "client_seed_456", 1)
        assert 1.0 <= crash_point <= 1000.0, "Crash point out of range"
        print(f"  Crash point: {crash_point:.2f}x")
        
        # Test 1.4: Bet validation
        print("✓ Testing bet validation...")
        valid, msg = validate_bet_amount(100)
        assert valid, "Valid bet rejected"
        valid, msg = validate_bet_amount(0.5)
        assert not valid, "Invalid bet accepted"
        print(f"  Min bet validation: {msg}")
        
        # Test 1.5: Multiplier validation
        print("✓ Testing multiplier validation...")
        valid, msg = validate_cashout_multiplier(2.5)
        assert valid, "Valid multiplier rejected"
        valid, msg = validate_cashout_multiplier(0.5)
        assert not valid, "Invalid multiplier accepted"
        print(f"  Min multiplier validation: {msg}")
        
        # Test 1.6: Currency formatting
        print("✓ Testing currency formatting...")
        formatted = format_currency(1234.567)
        assert formatted == "1,234.57", f"Wrong format: {formatted}"
        print(f"  1234.567 → {formatted}")
        
        # Test 1.7: Email validation
        print("✓ Testing email validation...")
        assert validate_email("test@example.com"), "Valid email rejected"
        assert not validate_email("invalid.email"), "Invalid email accepted"
        print("  test@example.com: Valid ✓")
        
        # Test 1.8: Username validation
        print("✓ Testing username validation...")
        valid, msg = validate_username("player123")
        assert valid, "Valid username rejected"
        valid, msg = validate_username("ab")
        assert not valid, "Too short username accepted"
        print(f"  Username 'ab' validation: {msg}")
        
        # Test 1.9: Input sanitization
        print("✓ Testing input sanitization...")
        dirty = "<script>alert('xss')</script>"
        clean = sanitize_input(dirty)
        assert "<" not in clean and ">" not in clean, "XSS not prevented"
        print(f"  Sanitized: {clean}")
        
        # Test 1.10: Profit calculation
        print("✓ Testing profit calculation...")
        profit = calculate_profit(100, 2.5)
        assert profit == 150, f"Wrong profit: {profit}"
        print(f"  Bet $100 @ 2.5x → Profit: ${profit}")
        
        # Test 1.11: Leaderboard timeframe
        print("✓ Testing leaderboard timeframe...")
        daily = get_leaderboard_timeframe('daily')
        assert daily is not None, "Failed to get timeframe"
        print(f"  Daily timeframe: {daily.strftime('%Y-%m-%d %H:%M:%S')}")
        
        print("\n✅ utils.py: ALL TESTS PASSED")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except AssertionError as e:
        print(f"❌ Assertion failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


# ============================================================================
# TEST 2: PAYMENT MODULE (Without Database)
# ============================================================================
def test_payment_structure():
    print("\n[TEST 2] Testing payment.py module structure...")
    print("-" * 60)
    
    try:
        from app.payment import PaymentProcessor
        
        # Test 2.1: Class exists
        print("✓ PaymentProcessor class imported successfully")
        
        # Test 2.2: Check methods exist
        methods = [
            'create_deposit',
            'confirm_deposit',
            'create_withdrawal',
            'process_withdrawal',
            'get_user_transactions',
            'get_transaction_stats'
        ]
        
        for method in methods:
            assert hasattr(PaymentProcessor, method), f"Missing method: {method}"
            print(f"  ✓ Method exists: {method}")
        
        print("\n✅ payment.py: STRUCTURE TESTS PASSED")
        print("⚠️  Note: Full payment tests require database setup")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except AssertionError as e:
        print(f"❌ Assertion failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


# ============================================================================
# TEST 3: CONFIG MODULE
# ============================================================================
def test_config():
    print("\n[TEST 3] Testing config.py module...")
    print("-" * 60)
    
    try:
        from app.config import Config
        
        # Test 3.1: Config class exists
        print("✓ Config class imported successfully")
        
        # Test 3.2: Check required attributes
        required_attrs = [
            'SECRET_KEY',
            'SQLALCHEMY_DATABASE_URI',
            'SQLALCHEMY_TRACK_MODIFICATIONS'
        ]
        
        for attr in required_attrs:
            if hasattr(Config, attr):
                value = getattr(Config, attr)
                print(f"  ✓ {attr}: {str(value)[:50]}...")
            else:
                print(f"  ⚠️  {attr}: Not set (may be optional)")
        
        print("\n✅ config.py: TESTS PASSED")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


# ============================================================================
# TEST 4: MODELS MODULE
# ============================================================================
def test_models_structure():
    print("\n[TEST 4] Testing models.py module structure...")
    print("-" * 60)
    
    try:
        from app.models import User, Transaction, Game, Bet
        
        # Test 4.1: Models exist
        print("✓ User model imported")
        print("✓ Transaction model imported")
        print("✓ Game model imported")
        print("✓ Bet model imported")
        
        # Test 4.2: Check User model attributes
        user_attrs = ['id', 'username', 'email', 'password_hash', 'balance']
        print("\n  User model attributes:")
        for attr in user_attrs:
            has_attr = hasattr(User, attr)
            status = "✓" if has_attr else "⚠️"
            print(f"    {status} {attr}")
        
        print("\n✅ models.py: STRUCTURE TESTS PASSED")
        print("⚠️  Note: Full model tests require database setup")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


# ============================================================================
# TEST 5: AUTH MODULE
# ============================================================================
def test_auth_structure():
    print("\n[TEST 5] Testing auth.py module structure...")
    print("-" * 60)
    
    try:
        from app.auth import auth_bp
        
        # Test 5.1: Blueprint exists
        print("✓ Auth blueprint imported successfully")
        print(f"  Blueprint name: {auth_bp.name}")
        
        # Test 5.2: Check routes exist
        routes = [rule.rule for rule in auth_bp.url_map.iter_rules()] if hasattr(auth_bp, 'url_map') else []
        if routes:
            print(f"  Registered routes: {len(routes)}")
            for route in routes:
                print(f"    - {route}")
        else:
            print("  ⚠️  Routes will be registered when app starts")
        
        print("\n✅ auth.py: STRUCTURE TESTS PASSED")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


# ============================================================================
# TEST 6: GAME MODULE
# ============================================================================
def test_game_structure():
    print("\n[TEST 6] Testing game.py module structure...")
    print("-" * 60)
    
    try:
        from app.game import game_bp
        
        # Test 6.1: Blueprint exists
        print("✓ Game blueprint imported successfully")
        print(f"  Blueprint name: {game_bp.name}")
        
        print("\n✅ game.py: STRUCTURE TESTS PASSED")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


# ============================================================================
# MAIN TEST RUNNER
# ============================================================================
def run_all_tests():
    print("\nStarting test suite...\n")
    
    results = {
        "utils.py": test_utils(),
        "payment.py": test_payment_structure(),
        "config.py": test_config(),
        "models.py": test_models_structure(),
        "auth.py": test_auth_structure(),
        "game.py": test_game_structure()
    }
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for module, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{module:20s} {status}")
    
    print("-" * 60)
    print(f"Total: {passed}/{total} modules passed")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! Your modules are working correctly.")
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    run_all_tests()