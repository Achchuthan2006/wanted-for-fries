#!/usr/bin/env python3
"""
Regression test for "Wanted for Fries" FastAPI backend after data-only change
(added emotive interjections to INTERJECTIONS list).
"""
import requests
import json
from typing import Dict, Any, List

# Base URL from frontend/.env REACT_APP_BACKEND_URL with /api prefix
BASE_URL = "https://angel-game-release.preview.emergentagent.com/api"

def test_radio_endpoint_phase(phase: str, distance: int, fries: int = 10) -> Dict[str, Any]:
    """Test POST /api/radio with a specific phase and distance."""
    url = f"{BASE_URL}/radio"
    payload = {
        "phase": phase,
        "fries_collected": fries,
        "distance": distance
    }
    
    print(f"\n🧪 Testing POST /api/radio with phase='{phase}', distance={distance}, fries={fries}")
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        print(f"   Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"   ❌ ERROR: Expected 200, got {response.status_code}")
            print(f"   Response: {response.text}")
            return {"success": False, "error": f"HTTP {response.status_code}", "phase": phase}
        
        data = response.json()
        print(f"   Response: {json.dumps(data, indent=2)}")
        
        # Validate schema
        required_fields = ["line", "source", "stage", "callsign", "interjection"]
        missing_fields = [f for f in required_fields if f not in data]
        if missing_fields:
            print(f"   ❌ SCHEMA ERROR: Missing fields: {missing_fields}")
            return {"success": False, "error": f"Missing fields: {missing_fields}", "phase": phase}
        
        # Validate field values
        errors = []
        
        if not isinstance(data["line"], str) or len(data["line"]) == 0:
            errors.append("'line' must be a non-empty string")
        
        if data["source"] not in ["scripted", "ai"]:
            errors.append(f"'source' must be 'scripted' or 'ai', got '{data['source']}'")
        
        if data["stage"] not in ["serious", "confused", "exhausted", "existential"]:
            errors.append(f"'stage' must be one of [serious, confused, exhausted, existential], got '{data['stage']}'")
        
        if not isinstance(data["callsign"], str) or len(data["callsign"]) == 0:
            errors.append("'callsign' must be a non-empty string")
        
        if not isinstance(data["interjection"], str):
            errors.append(f"'interjection' must be a string (can be empty), got type {type(data['interjection'])}")
        
        if errors:
            print(f"   ❌ VALIDATION ERRORS:")
            for err in errors:
                print(f"      - {err}")
            return {"success": False, "error": errors, "phase": phase, "data": data}
        
        print(f"   ✅ Valid RadioResponse schema")
        return {"success": True, "phase": phase, "data": data}
        
    except requests.exceptions.RequestException as e:
        print(f"   ❌ REQUEST ERROR: {e}")
        return {"success": False, "error": str(e), "phase": phase}
    except json.JSONDecodeError as e:
        print(f"   ❌ JSON DECODE ERROR: {e}")
        return {"success": False, "error": f"Invalid JSON: {e}", "phase": phase}


def test_legacy_alias_mapping(alias: str, expected_stage: str, distance: int) -> Dict[str, Any]:
    """Test that legacy aliases map to correct stages."""
    url = f"{BASE_URL}/radio"
    payload = {
        "phase": alias,
        "fries_collected": 10,
        "distance": distance
    }
    
    print(f"\n🧪 Testing legacy alias '{alias}' -> expected stage '{expected_stage}'")
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        
        if response.status_code != 200:
            print(f"   ❌ ERROR: Expected 200, got {response.status_code}")
            return {"success": False, "error": f"HTTP {response.status_code}", "alias": alias}
        
        data = response.json()
        returned_stage = data.get("stage")
        
        if returned_stage == expected_stage:
            print(f"   ✅ Correct mapping: '{alias}' -> '{returned_stage}'")
            return {"success": True, "alias": alias, "stage": returned_stage}
        else:
            print(f"   ❌ MAPPING ERROR: Expected stage '{expected_stage}', got '{returned_stage}'")
            return {"success": False, "error": f"Wrong stage mapping", "alias": alias, "expected": expected_stage, "got": returned_stage}
            
    except Exception as e:
        print(f"   ❌ ERROR: {e}")
        return {"success": False, "error": str(e), "alias": alias}


def test_radio_multiple_calls(num_calls: int = 15) -> Dict[str, Any]:
    """Call /api/radio multiple times to exercise random scripted/AI branch and interjection chance."""
    url = f"{BASE_URL}/radio"
    
    print(f"\n🧪 Testing POST /api/radio {num_calls} times to exercise randomness")
    
    results = []
    scripted_count = 0
    ai_count = 0
    interjection_count = 0
    errors = []
    
    for i in range(num_calls):
        payload = {
            "phase": "confused",
            "fries_collected": 10 + i,
            "distance": 500 + (i * 10)
        }
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code != 200:
                errors.append(f"Call {i+1}: HTTP {response.status_code}")
                continue
            
            data = response.json()
            
            # Count sources
            if data.get("source") == "scripted":
                scripted_count += 1
            elif data.get("source") == "ai":
                ai_count += 1
            
            # Count interjections
            if data.get("interjection") and len(data.get("interjection", "")) > 0:
                interjection_count += 1
            
            results.append(data)
            
        except Exception as e:
            errors.append(f"Call {i+1}: {str(e)}")
    
    print(f"   Completed {len(results)}/{num_calls} calls")
    print(f"   Scripted: {scripted_count}, AI: {ai_count}")
    print(f"   Interjections: {interjection_count}/{num_calls} ({interjection_count/num_calls*100:.1f}%)")
    
    if errors:
        print(f"   ❌ ERRORS encountered:")
        for err in errors:
            print(f"      - {err}")
        return {"success": False, "errors": errors, "completed": len(results), "total": num_calls}
    
    print(f"   ✅ All {num_calls} calls succeeded with valid schema")
    return {
        "success": True,
        "total_calls": num_calls,
        "scripted": scripted_count,
        "ai": ai_count,
        "interjections": interjection_count
    }


def test_scores_submit() -> Dict[str, Any]:
    """Test POST /api/scores endpoint."""
    url = f"{BASE_URL}/scores"
    payload = {
        "player": "Angel",
        "distance": 150,
        "fries": 12
    }
    
    print(f"\n🧪 Testing POST /api/scores")
    print(f"   Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        print(f"   Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"   ❌ ERROR: Expected 200, got {response.status_code}")
            print(f"   Response: {response.text}")
            return {"success": False, "error": f"HTTP {response.status_code}"}
        
        data = response.json()
        print(f"   Response: {json.dumps(data, indent=2)}")
        
        # Validate ScoreRecord schema
        required_fields = ["id", "player", "distance", "fries", "timestamp"]
        missing_fields = [f for f in required_fields if f not in data]
        if missing_fields:
            print(f"   ❌ SCHEMA ERROR: Missing fields: {missing_fields}")
            return {"success": False, "error": f"Missing fields: {missing_fields}"}
        
        # Validate field types and values
        errors = []
        
        if not isinstance(data["id"], str) or len(data["id"]) == 0:
            errors.append("'id' must be a non-empty string (uuid)")
        
        if data["player"] != payload["player"]:
            errors.append(f"'player' mismatch: expected '{payload['player']}', got '{data['player']}'")
        
        if data["distance"] != payload["distance"]:
            errors.append(f"'distance' mismatch: expected {payload['distance']}, got {data['distance']}")
        
        if data["fries"] != payload["fries"]:
            errors.append(f"'fries' mismatch: expected {payload['fries']}, got {data['fries']}")
        
        if not isinstance(data["timestamp"], str):
            errors.append(f"'timestamp' must be a string, got {type(data['timestamp'])}")
        
        if errors:
            print(f"   ❌ VALIDATION ERRORS:")
            for err in errors:
                print(f"      - {err}")
            return {"success": False, "error": errors, "data": data}
        
        print(f"   ✅ Valid ScoreRecord schema")
        return {"success": True, "data": data}
        
    except Exception as e:
        print(f"   ❌ ERROR: {e}")
        return {"success": False, "error": str(e)}


def test_scores_top(expected_player: str = "Angel") -> Dict[str, Any]:
    """Test GET /api/scores/top endpoint."""
    url = f"{BASE_URL}/scores/top"
    
    print(f"\n🧪 Testing GET /api/scores/top")
    
    try:
        response = requests.get(url, timeout=10)
        print(f"   Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"   ❌ ERROR: Expected 200, got {response.status_code}")
            print(f"   Response: {response.text}")
            return {"success": False, "error": f"HTTP {response.status_code}"}
        
        data = response.json()
        print(f"   Response: {json.dumps(data, indent=2)}")
        
        # Validate response is an array
        if not isinstance(data, list):
            print(f"   ❌ ERROR: Expected array, got {type(data)}")
            return {"success": False, "error": f"Expected array, got {type(data)}"}
        
        # Check max 10 items
        if len(data) > 10:
            print(f"   ❌ ERROR: Expected max 10 items, got {len(data)}")
            return {"success": False, "error": f"Too many items: {len(data)}"}
        
        # Check sorted by distance descending
        if len(data) > 1:
            distances = [item.get("distance", 0) for item in data]
            if distances != sorted(distances, reverse=True):
                print(f"   ❌ ERROR: Not sorted by distance descending")
                return {"success": False, "error": "Not sorted by distance descending"}
        
        # Check if expected player appears
        player_found = any(item.get("player") == expected_player for item in data)
        if not player_found:
            print(f"   ⚠️  WARNING: Expected player '{expected_player}' not found in top scores")
        else:
            print(f"   ✅ Player '{expected_player}' found in top scores")
        
        print(f"   ✅ Valid top scores response ({len(data)} items)")
        return {"success": True, "count": len(data), "player_found": player_found}
        
    except Exception as e:
        print(f"   ❌ ERROR: {e}")
        return {"success": False, "error": str(e)}


def main():
    """Run all regression tests."""
    print("=" * 80)
    print("REGRESSION TEST: Wanted for Fries Backend")
    print("Testing after data-only change (added emotive interjections)")
    print("=" * 80)
    
    all_results = []
    
    # Test 1: POST /api/radio with different phases
    print("\n" + "=" * 80)
    print("TEST 1: POST /api/radio with different phases")
    print("=" * 80)
    
    phase_tests = [
        ("serious", 100),
        ("confused", 500),
        ("exhausted", 1200),
        ("existential", 2000),
    ]
    
    for phase, distance in phase_tests:
        result = test_radio_endpoint_phase(phase, distance)
        all_results.append(result)
    
    # Test 2: Legacy aliases
    print("\n" + "=" * 80)
    print("TEST 2: Legacy alias mapping")
    print("=" * 80)
    
    alias_tests = [
        ("early", "serious", 100),
        ("mid", "confused", 500),
        ("late", "existential", 1500),
    ]
    
    for alias, expected_stage, distance in alias_tests:
        result = test_legacy_alias_mapping(alias, expected_stage, distance)
        all_results.append(result)
    
    # Test 3: Multiple calls to exercise randomness
    print("\n" + "=" * 80)
    print("TEST 3: Multiple calls to exercise randomness")
    print("=" * 80)
    
    result = test_radio_multiple_calls(15)
    all_results.append(result)
    
    # Test 4: POST /api/scores
    print("\n" + "=" * 80)
    print("TEST 4: POST /api/scores")
    print("=" * 80)
    
    result = test_scores_submit()
    all_results.append(result)
    
    # Test 5: GET /api/scores/top
    print("\n" + "=" * 80)
    print("TEST 5: GET /api/scores/top")
    print("=" * 80)
    
    result = test_scores_top()
    all_results.append(result)
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    total_tests = len(all_results)
    passed_tests = sum(1 for r in all_results if r.get("success"))
    failed_tests = total_tests - passed_tests
    
    print(f"\nTotal tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {failed_tests}")
    
    if failed_tests > 0:
        print("\n❌ FAILED TESTS:")
        for i, result in enumerate(all_results):
            if not result.get("success"):
                print(f"   {i+1}. {result}")
        print("\n🔴 REGRESSION TEST FAILED")
        return 1
    else:
        print("\n✅ ALL TESTS PASSED")
        print("🟢 REGRESSION TEST SUCCESSFUL")
        return 0


if __name__ == "__main__":
    exit(main())
