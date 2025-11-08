#!/usr/bin/env python3
"""
Test script for multi-agent control system
Demonstrates controlling multiple agents simultaneously in Unreal Engine
"""

import os
import sys
import json
import time
import asyncio
import argparse
from pathlib import Path
from typing import Dict, List
from concurrent.futures import ThreadPoolExecutor

# Add Python path for UE dependencies
_project_root = Path(__file__).resolve().parents[2]
_site = _project_root / "Intermediate" / "PipInstall" / "Lib" / "site-packages"
if str(_site) not in sys.path:
    sys.path.insert(0, str(_site))

from turn_based_agent import TurnBasedAgent


class MultiAgentController:
    """Controller for managing multiple agents simultaneously"""
    
    def __init__(self, mcp_url: str = "http://localhost:8000/mcp"):
        self.mcp_url = mcp_url
        self.agents: Dict[str, TurnBasedAgent] = {}
        self.executor = ThreadPoolExecutor(max_workers=5)
        
    def create_agent(self, agent_id: str, session_id: str = None) -> TurnBasedAgent:
        """Create a new agent with specified ID"""
        if agent_id in self.agents:
            return self.agents[agent_id]
            
        agent = TurnBasedAgent(
            session_id=session_id or f"multi-{agent_id}-{int(time.time())}",
            agent_id=agent_id,
            mcp_url=self.mcp_url
        )
        self.agents[agent_id] = agent
        print(f"Created agent: {agent_id}")
        return agent
    
    def run_agent_turn(self, agent_id: str, prompt: str, persona_traits: Dict = None):
        """Run a turn for specific agent"""
        if agent_id not in self.agents:
            print(f"Agent {agent_id} not found")
            return None
            
        agent = self.agents[agent_id]
        turn_id = agent.start_turn(prompt, persona_traits)
        print(f"Agent {agent_id} started turn {turn_id}: {prompt}")
        return turn_id
    
    def run_parallel_turns(self, agent_prompts: Dict[str, str]):
        """Run turns for multiple agents in parallel"""
        futures = []
        for agent_id, prompt in agent_prompts.items():
            if agent_id not in self.agents:
                self.create_agent(agent_id)
            future = self.executor.submit(self.run_agent_turn, agent_id, prompt)
            futures.append((agent_id, future))
        
        # Wait for all to complete
        results = {}
        for agent_id, future in futures:
            try:
                turn_id = future.result(timeout=30)
                results[agent_id] = turn_id
            except Exception as e:
                print(f"Agent {agent_id} failed: {e}")
                results[agent_id] = None
        
        return results
    
    def cleanup(self):
        """Clean up resources"""
        self.executor.shutdown(wait=True)
        for agent in self.agents.values():
            if hasattr(agent, 'cleanup'):
                agent.cleanup()


def test_scenario_1(controller: MultiAgentController):
    """Test Scenario 1: Two agents exploring independently"""
    print("\n=== Test Scenario 1: Independent Exploration ===")
    
    # Create two agents
    controller.create_agent("agent_0")
    controller.create_agent("agent_1")
    
    # Run parallel exploration
    prompts = {
        "agent_0": "Look around and explore to your left",
        "agent_1": "Look around and explore to your right"
    }
    
    results = controller.run_parallel_turns(prompts)
    print(f"Turn results: {results}")
    
    # Wait for actions to complete
    time.sleep(3)
    
    # Have them move in opposite directions
    prompts = {
        "agent_0": "Move forward and turn left",
        "agent_1": "Move forward and turn right"
    }
    
    results = controller.run_parallel_turns(prompts)
    print(f"Movement results: {results}")
    
    time.sleep(3)


def test_scenario_2(controller: MultiAgentController):
    """Test Scenario 2: Coordinated team behavior"""
    print("\n=== Test Scenario 2: Coordinated Team ===")
    
    # Create a team of three agents with different roles
    personas = {
        "leader": {
            "archetype": "leader",
            "base_emotion": "confident",
            "personality": "Takes charge and guides the team",
            "goals": ["lead", "protect", "coordinate"]
        },
        "scout": {
            "archetype": "explorer", 
            "base_emotion": "alert",
            "personality": "Quick and observant, reports findings",
            "goals": ["scout", "observe", "report"]
        },
        "guardian": {
            "archetype": "protector",
            "base_emotion": "vigilant", 
            "personality": "Stays close to leader, watches for threats",
            "goals": ["protect", "follow", "defend"]
        }
    }
    
    # Create agents with personas
    for agent_id in personas.keys():
        controller.create_agent(agent_id)
    
    # Coordinated team movement
    prompts = {
        "leader": "Move forward confidently",
        "scout": "Run ahead and look around quickly",
        "guardian": "Follow the leader closely"
    }
    
    # Run with persona traits
    futures = []
    for agent_id, prompt in prompts.items():
        agent = controller.agents[agent_id]
        turn_id = agent.start_turn(prompt, personas[agent_id])
        futures.append((agent_id, turn_id))
        print(f"{agent_id}: {prompt}")
    
    time.sleep(5)
    
    # Team reaction
    prompts = {
        "leader": "Stop and assess the situation",
        "scout": "Jump and look for higher ground",
        "guardian": "Sprint to defensive position"
    }
    
    results = controller.run_parallel_turns(prompts)
    print(f"Team reaction results: {results}")
    
    time.sleep(3)


def test_scenario_3(controller: MultiAgentController):
    """Test Scenario 3: Stress test with many agents"""
    print("\n=== Test Scenario 3: Multiple Agent Stress Test ===")
    
    num_agents = 5
    
    # Create multiple agents
    for i in range(num_agents):
        controller.create_agent(f"agent_{i}")
    
    # Random actions for all agents
    import random
    actions = ["jump", "look around", "move forward", "turn right", "turn left", "sprint"]
    
    prompts = {}
    for i in range(num_agents):
        action = random.choice(actions)
        prompts[f"agent_{i}"] = f"Perform action: {action}"
    
    print(f"Running {num_agents} agents with random actions...")
    results = controller.run_parallel_turns(prompts)
    print(f"All agents executed: {len([r for r in results.values() if r is not None])}/{num_agents}")
    
    time.sleep(3)


def main():
    parser = argparse.ArgumentParser(description="Test multi-agent control system")
    parser.add_argument("--mcp-url", default="http://localhost:8000/mcp", help="MCP server URL")
    parser.add_argument("--scenario", type=int, choices=[1, 2, 3], help="Test scenario to run")
    parser.add_argument("--all", action="store_true", help="Run all test scenarios")
    
    args = parser.parse_args()
    
    # Ensure MCP server is running
    print("Multi-Agent Control Test Suite")
    print("===============================")
    print(f"MCP URL: {args.mcp_url}")
    print("\nNote: Ensure the following are running:")
    print("1. Unreal Engine with StrandsInputServer plugin")
    print("2. MCP server (python server.py)")
    print("3. Multiple player controllers spawned in UE")
    print()
    
    controller = MultiAgentController(args.mcp_url)
    
    try:
        if args.all:
            test_scenario_1(controller)
            test_scenario_2(controller)
            test_scenario_3(controller)
        elif args.scenario:
            if args.scenario == 1:
                test_scenario_1(controller)
            elif args.scenario == 2:
                test_scenario_2(controller)
            elif args.scenario == 3:
                test_scenario_3(controller)
        else:
            # Run scenario 1 by default
            test_scenario_1(controller)
    
    finally:
        print("\n=== Cleanup ===")
        controller.cleanup()
        print("Test completed")


if __name__ == "__main__":
    main()