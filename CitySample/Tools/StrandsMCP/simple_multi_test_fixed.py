#!/usr/bin/env python3
"""
Simple test script to verify multi-agent control
"""

import socket
import json
import time

def send_command(cmd_data, host="127.0.0.1", port=17777):
    """Send a JSON command to Unreal StrandsInputServer"""
    try:
        line = json.dumps(cmd_data, separators=(",", ":")) + "\n"
        data = line.encode("utf-8")
        with socket.create_connection((host, port), timeout=2.0) as sock:
            sock.sendall(data)
        print(f"Sent: {cmd_data}")
        return True
    except Exception as e:
        print(f"Failed to send command: {e}")
        return False

def test_single_agent():
    """Test controlling a single agent with agent_id"""
    print("\n=== Testing Single Agent Control ===")
    
    # Test default agent
    print("\n1. Testing default agent (no agent_id):")
    send_command({"cmd": "look", "yawRate": 45, "duration": 2})
    time.sleep(0.5)
    send_command({"cmd": "jump"})
    time.sleep(0.5)
    send_command({"cmd": "move", "forward": 1.0, "duration": 2})
    
    time.sleep(3)
    
    # Test agent_0 specifically
    print("\n2. Testing agent_0 (explicit):")
    send_command({"cmd": "look", "yawRate": -45, "duration": 2, "agent_id": "agent_0"})
    time.sleep(0.5)
    send_command({"cmd": "jump", "agent_id": "agent_0"})
    time.sleep(0.5)
    send_command({"cmd": "move", "forward": -1.0, "duration": 2, "agent_id": "agent_0"})
    
    print("\n[OK] Single agent commands sent")

def test_multi_agent():
    """Test controlling multiple agents simultaneously"""
    print("\n=== Testing Multi-Agent Control ===")
    print("Note: Ensure you have spawned additional players in UE (DebugCreatePlayer 1)")
    
    # Agent 0 actions
    print("\n1. Agent 0 - Turn left and move:")
    send_command({"cmd": "look", "yawRate": -90, "duration": 1, "agent_id": "agent_0"})
    send_command({"cmd": "move", "forward": 1.0, "right": 0.5, "duration": 3, "agent_id": "agent_0"})
    
    # Agent 1 actions  
    print("\n2. Agent 1 - Turn right and move:")
    send_command({"cmd": "look", "yawRate": 90, "duration": 1, "agent_id": "agent_1"})
    send_command({"cmd": "move", "forward": 1.0, "right": -0.5, "duration": 3, "agent_id": "agent_1"})
    
    time.sleep(1)
    
    # Different actions for each
    print("\n3. Different actions:")
    send_command({"cmd": "jump", "agent_id": "agent_0"})
    send_command({"cmd": "sprint", "enabled": True, "agent_id": "agent_1"})
    
    time.sleep(2)
    
    # Stop sprint for agent 1
    send_command({"cmd": "sprint", "enabled": False, "agent_id": "agent_1"})
    
    print("\n[OK] Multi-agent commands sent")

def test_coordinated():
    """Test coordinated multi-agent behavior"""
    print("\n=== Testing Coordinated Behavior ===")
    
    # Both agents jump together
    print("\n1. Synchronized jump:")
    send_command({"cmd": "jump", "agent_id": "agent_0"})
    send_command({"cmd": "jump", "agent_id": "agent_1"})
    
    time.sleep(1)
    
    # Circle formation
    print("\n2. Circle formation:")
    for i in range(4):
        send_command({"cmd": "move", "forward": 0.5, "right": 1.0, "duration": 1, "agent_id": "agent_0"})
        send_command({"cmd": "move", "forward": 0.5, "right": -1.0, "duration": 1, "agent_id": "agent_1"})
        time.sleep(1)
    
    print("\n[OK] Coordinated behavior sent")

def test_screenshot_and_state():
    """Test screenshot and state capture with agent_id"""
    print("\n=== Testing State Capture ===")
    
    # Capture state for default agent
    send_command({
        "cmd": "state", 
        "path": "C:/Users/Administrator/Documents/Unreal Projects/CitySample/Saved/test_agent_default_state.json",
        "agent_id": "default"
    })
    
    # Capture state for agent_0
    send_command({
        "cmd": "state",
        "path": "C:/Users/Administrator/Documents/Unreal Projects/CitySample/Saved/test_agent_0_state.json", 
        "agent_id": "agent_0"
    })
    
    # Screenshot (global, includes agent_id for logging)
    send_command({
        "cmd": "screenshot",
        "path": "C:/Users/Administrator/Documents/Unreal Projects/CitySample/Saved/test_multi_agent.png",
        "agent_id": "agent_0"
    })
    
    print("\n[OK] State capture commands sent")

def main():
    print("Multi-Agent Control Direct Test")
    print("================================")
    print("This script sends commands directly to Unreal StrandsInputServer")
    print("Make sure Unreal Engine is running with the plugin enabled!")
    
    import sys
    if len(sys.argv) > 1:
        if sys.argv[1] == "single":
            test_single_agent()
        elif sys.argv[1] == "multi":
            test_multi_agent()
        elif sys.argv[1] == "coordinated":
            test_coordinated()
        elif sys.argv[1] == "state":
            test_screenshot_and_state()
        elif sys.argv[1] == "all":
            test_single_agent()
            time.sleep(2)
            test_multi_agent()
            time.sleep(2)
            test_coordinated()
            time.sleep(2)
            test_screenshot_and_state()
    else:
        # Run single agent test by default
        test_single_agent()
        print("\nTo test other modes, run with:")
        print("  python simple_multi_test_fixed.py single       - Test single agent")
        print("  python simple_multi_test_fixed.py multi        - Test multiple agents")
        print("  python simple_multi_test_fixed.py coordinated  - Test coordinated behavior")
        print("  python simple_multi_test_fixed.py state        - Test state capture")
        print("  python simple_multi_test_fixed.py all          - Run all tests")

if __name__ == "__main__":
    main()