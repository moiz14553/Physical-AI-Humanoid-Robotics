---
sidebar_position: 8
---
<!--
This chapter follows:
Physical AI & Humanoid Robotics – AI-Native Textbook Constitution v1.0.1
-->

# Chapter 7 — Final Humanoid Project

## Complete Integration: Command Processing to Object Manipulation

### Overview

The final humanoid project represents the culmination of all Physical AI concepts covered in this book. It demonstrates how to integrate perception, planning, navigation, and manipulation systems into a complete humanoid robot that can understand natural language commands and execute complex tasks in human environments.

The project architecture follows the command-to-manipulation pipeline:
- **Command**: Natural language command processing
- **Plan**: High-level task and motion planning
- **Navigate**: Safe navigation to task location
- **Detect**: Object detection and localization
- **Manipulate**: Precise object manipulation

This chapter provides a complete implementation of a humanoid robot system that can process voice commands, navigate to locations, detect objects, and manipulate them appropriately.

```
Complete Humanoid Robot System:

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   HUMAN         │    │   LANGUAGE      │    │   TASK          │
│   COMMAND       │───▶│   PROCESSING    │───▶│   PLANNING      │
│                 │    │   (Whisper)     │    │   (LLM)         │
│ • "Bring me     │    │ • ASR           │    │ • Action        │
│   the water"    │    │ • NLU           │    │   sequencing    │
│                 │    │ • Intent        │    │ • Constraint    │
│                 │    │   recognition   │    │   checking      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌────────────────────────────────┘
         │              │
         ▼              ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   NAVIGATION    │    │   PERCEPTION    │    │   MANIPULATION  │
│   SYSTEM        │    │   SYSTEM        │    │   SYSTEM        │
│                 │    │                 │    │                 │
│ • Path planning │    │ • Object        │    │ • Arm control   │
│ • Obstacle      │    │   detection     │    │ • Grasp         │
│   avoidance     │    │ • Pose          │    │   planning      │
│ • Localization  │    │   estimation    │    │ • Trajectory    │
└─────────────────┘    └─────────────────┘    │   generation    │
         │                       │             └─────────────────┘
         └───────────────────────┼───────────────────────┘
                                 ▼
                    ┌─────────────────────────┐
                    │     HUMANOID            │
                    │    ROBOT CONTROL        │
                    │                         │
                    │ • Motion control        │
                    │ • Balance maintenance   │
                    │ • Safety monitoring     │
                    │ • State management      │
                    └─────────────────────────┘
```

### Voice Command Processing for Humanoid Robots

The first step in our complete humanoid system is processing natural language voice commands. This system integrates speech recognition with natural language understanding.

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from audio_common_msgs.msg import AudioData
from geometry_msgs.msg import PoseStamped
import speech_recognition as sr
import threading
import queue
import time
import re
from typing import Dict, Tuple

class HumanoidVoiceProcessor(Node):
    """
    Voice processing node for humanoid robot command processing
    """
    
    def __init__(self):
        super().__init__('humanoid_voice_processor')
        
        # Publishers
        self.command_pub = self.create_publisher(String, '/robot_commands', 10)
        self.status_pub = self.create_publisher(String, '/voice_status', 10)
        
        # Initialize speech recognition
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Audio processing
        self.audio_queue = queue.Queue()
        self.listening = True
        self.is_processing = False
        
        # Voice command state
        self.known_commands = {
            'bring': ['bring', 'get', 'fetch', 'carry'],
            'go_to': ['go to', 'move to', 'navigate to', 'walk to'],
            'pick_up': ['pick up', 'take', 'grab', 'lift'],
            'put_down': ['put down', 'place', 'set down'],
            'follow': ['follow', 'come with', 'accompany'],
            'stop': ['stop', 'halt', 'pause'],
            'help': ['help', 'assist', 'what can you do'],
            'status': ['status', 'report', 'what are you doing']
        }
        
        # Start audio processing thread
        self.audio_thread = threading.Thread(target=self.audio_worker, daemon=True)
        self.audio_thread.start()
        
        self.get_logger().info('Humanoid Voice Processor initialized')

    def audio_worker(self):
        """Background thread for continuous audio processing"""
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)
            
            while rclpy.ok() and self.listening:
                try:
                    # Listen for audio with timeout
                    audio = self.recognizer.listen(source, timeout=1.0, phrase_time_limit=5.0)
                    self.audio_queue.put(audio)
                    
                except sr.WaitTimeoutError:
                    continue
                except Exception as e:
                    self.get_logger().error(f'Audio recording error: {e}')
                    time.sleep(0.1)

    def process_audio(self):
        """Process audio from queue"""
        while not self.audio_queue.empty() and not self.is_processing:
            audio = self.audio_queue.get()
            
            try:
                # Process with Whisper (simulated here)
                # In practice, this would use Whisper API or local model
                command = self.transcribe_and_parse_command(audio)
                
                if command:
                    self.is_processing = True
                    
                    # Publish the parsed command
                    cmd_msg = String()
                    cmd_msg.data = command
                    self.command_pub.publish(cmd_msg)
                    
                    # Update status
                    status_msg = String()
                    status_msg.data = f"Received command: {command}"
                    self.status_pub.publish(status_msg)
                    
                    self.get_logger().info(f'Processed command: {command}')
                    
                    # Small delay to prevent processing multiple similar commands
                    time.sleep(0.5)
                    self.is_processing = False
                    
            except Exception as e:
                self.get_logger().error(f'Error processing audio: {e}')
                self.is_processing = False

    def transcribe_and_parse_command(self, audio) -> str:
        """
        Simulate Whisper transcription and parse the command
        In practice, this would connect to actual Whisper model
        """
        # This is a simulation - in real implementation:
        # 1. Send audio to Whisper for transcription
        # 2. Parse the transcribed text for robot commands
        
        # For simulation, we'll generate a command based on common patterns
        import random
        
        # Common command templates
        command_templates = [
            "bring me the water bottle",
            "go to the kitchen",
            "pick up the red cup",
            "bring me my keys",
            "go to the living room",
            "grab the book",
            "stop",
            "help"
        ]
        
        # 90% of the time, return a valid command, 10% return noise
        if random.random() > 0.1:
            command = random.choice(command_templates)
        else:
            command = "unrecognized audio"  # Simulate noise
        
        return command if command != "unrecognized audio" else None

    def validate_command(self, command: str) -> bool:
        """Validate that the command is appropriate for the humanoid robot"""
        command_lower = command.lower()
        
        # Check if command contains known action keywords
        for action_type, keywords in self.known_commands.items():
            for keyword in keywords:
                if keyword in command_lower:
                    return True
        
        return False

    def run_voice_loop(self):
        """Main voice processing loop"""
        while rclpy.ok():
            self.process_audio()
            time.sleep(0.01)


def main(args=None):
    rclpy.init(args=args)
    voice_processor = HumanoidVoiceProcessor()
    
    try:
        voice_processor.run_voice_loop()
    except KeyboardInterrupt:
        print('Humanoid Voice Processor shutting down')
    finally:
        voice_processor.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Task Planning System for Humanoid Commands

The planning system takes high-level commands and decomposes them into executable steps for the humanoid robot.

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Pose, PoseStamped
from action_msgs.msg import GoalStatus
from typing import Dict, List, Tuple
import json
import re

class HumanoidTaskPlanner(Node):
    """
    Task planning system for humanoid robot commands
    """
    
    def __init__(self):
        super().__init__('humanoid_task_planner')
        
        # Publishers
        self.plan_pub = self.create_publisher(String, '/execution_plan', 10)
        self.goal_pub = self.create_publisher(PoseStamped, '/move_base_simple/goal', 10)
        self.status_pub = self.create_publisher(String, '/planner_status', 10)
        
        # Subscribers
        self.command_sub = self.create_subscription(
            String, '/robot_commands', self.command_callback, 10
        )
        self.scene_sub = self.create_subscription(
            String, '/scene_description', self.scene_callback, 10
        )
        self.object_sub = self.create_subscription(
            String, '/object_detections', self.object_callback, 10
        )
        
        # Planning state
        self.scene_description = ""
        self.object_detections = {}
        self.known_locations = {
            'kitchen': {'x': 3.0, 'y': 2.0, 'theta': 0.0},
            'living room': {'x': -1.0, 'y': -1.0, 'theta': 0.0},
            'bedroom': {'x': 2.0, 'y': -2.0, 'theta': 0.0},
            'office': {'x': -2.0, 'y': 1.0, 'theta': 0.0},
            'dining room': {'x': 1.0, 'y': 1.0, 'theta': 0.0}
        }
        
        self.get_logger().info('Humanoid Task Planner initialized')

    def command_callback(self, msg):
        """Process incoming robot commands and generate execution plans"""
        command = msg.data.lower().strip()
        self.get_logger().info(f'Planning for command: {command}')
        
        # Generate plan based on command and current context
        plan = self.generate_execution_plan(command)
        
        if plan:
            # Publish the plan
            plan_msg = String()
            plan_msg.data = json.dumps(plan)
            self.plan_pub.publish(plan_msg)
            
            # Update status
            status_msg = String()
            status_msg.data = f"Generated plan with {len(plan)} steps for: {command}"
            self.status_pub.publish(status_msg)
            
            self.get_logger().info(f'Published plan with {len(plan)} steps')
        else:
            # Publish empty plan to indicate failure
            empty_plan_msg = String()
            empty_plan_msg.data = json.dumps([])
            self.plan_pub.publish(empty_plan_msg)
            
            status_msg = String()
            status_msg.data = f"Failed to generate plan for: {command}"
            self.status_pub.publish(status_msg)

    def scene_callback(self, msg):
        """Update with current scene description"""
        self.scene_description = msg.data

    def object_callback(self, msg):
        """Update with object detection information"""
        try:
            self.object_detections = json.loads(msg.data)
        except json.JSONDecodeError:
            self.get_logger().warn('Invalid object detection format')

    def generate_execution_plan(self, command: str) -> List[Dict]:
        """
        Generate execution plan from natural language command
        """
        # Parse command to understand intent
        intent, targets = self.parse_command(command)
        
        if not intent:
            self.get_logger().warn(f'Could not understand command: {command}')
            return []
        
        # Generate appropriate plan based on intent
        plan = []
        
        if intent == 'bring':
            # Plan: navigate to object location -> pick up -> navigate to user -> put down
            object_name = targets[0] if targets else None
            
            if object_name:
                # Find object in current detections or scene
                object_pose = self.find_object_location(object_name)
                
                if object_pose:
                    plan.extend([
                        {
                            'step': 1,
                            'action': 'navigate',
                            'target': object_pose,
                            'description': f'Navigating to {object_name}'
                        },
                        {
                            'step': 2,
                            'action': 'manipulate',
                            'target': object_name,
                            'description': f'Picking up {object_name}'
                        },
                        {
                            'step': 3,
                            'action': 'navigate',
                            'target': 'user_location',
                            'description': 'Returning to user location'
                        },
                        {
                            'step': 4,
                            'action': 'manipulate',
                            'target': 'release',
                            'description': f'Placing {object_name} near user'
                        }
                    ])
                else:
                    # Search for object first
                    plan.extend([
                        {
                            'step': 1,
                            'action': 'search',
                            'target': object_name,
                            'description': f'Searching for {object_name}'
                        },
                        # If found, continue with navigation/manipulation steps
                    ])
        
        elif intent == 'go_to':
            # Plan: navigate to location
            location_name = targets[0] if targets else None
            
            if location_name:
                location_pose = self.known_locations.get(location_name)
                
                if location_pose:
                    plan.append({
                        'step': 1,
                        'action': 'navigate',
                        'target': location_pose,
                        'description': f'Navigating to {location_name}'
                    })
                else:
                    # Try to find location in scene description
                    location_pose = self.find_location_in_scene(location_name)
                    if location_pose:
                        plan.append({
                            'step': 1,
                            'action': 'navigate',
                            'target': location_pose,
                            'description': f'Navigating to {location_name}'
                        })
                    else:
                        self.get_logger().warn(f'Location not found: {location_name}')
                        return []
        
        elif intent == 'pick_up':
            # Plan: navigate to object -> pick up
            object_name = targets[0] if targets else None
            
            if object_name:
                object_pose = self.find_object_location(object_name)
                
                if object_pose:
                    plan.extend([
                        {
                            'step': 1,
                            'action': 'navigate',
                            'target': object_pose,
                            'description': f'Navigating to {object_name}'
                        },
                        {
                            'step': 2,
                            'action': 'manipulate',
                            'target': object_name,
                            'description': f'Picking up {object_name}'
                        }
                    ])
        
        elif intent == 'put_down':
            # Plan: find appropriate placement location -> place object
            plan.append({
                'step': 1,
                'action': 'find_placement',
                'target': 'appropriate_surface',
                'description': 'Finding appropriate placement location'
            })
        
        elif intent == 'stop':
            plan.append({
                'step': 1,
                'action': 'stop',
                'target': 'immediate',
                'description': 'Stopping all current actions'
            })
        
        elif intent == 'help':
            plan.append({
                'step': 1,
                'action': 'provide_help',
                'target': 'user',
                'description': 'Providing help information'
            })
        
        else:
            self.get_logger().warn(f'Unknown intent: {intent}')
            return []
        
        return plan

    def parse_command(self, command: str) -> Tuple[str, List[str]]:
        """
        Parse natural language command to extract intent and targets
        """
        # Command patterns and their intents
        patterns = [
            (r'(?:bring|get|fetch) me (.+)', 'bring'),
            (r'(?:go to|move to|navigate to|walk to) (.+)', 'go_to'),
            (r'(?:pick up|take|grab|lift) (.+)', 'pick_up'),
            (r'(?:put down|place|set down) (.+)', 'put_down'),
            (r'(?:put|place) (.+) (?:on|in) (.+)', 'manipulate'),
            (r'(?:follow|come with|accompany) (.+)', 'follow'),
            (r'stop|halt|pause', 'stop'),
            (r'help|assist|what can you do', 'help'),
            (r'status|report|what are you doing', 'status')
        ]
        
        for pattern, intent in patterns:
            match = re.search(pattern, command)
            if match:
                targets = [g.strip() for g in match.groups() if g.strip()]
                return intent, targets
        
        return None, []

    def find_object_location(self, object_name: str) -> Dict:
        """
        Find object location in current scene
        """
        # First check object detections
        if object_name in self.object_detections:
            detection = self.object_detections[object_name]
            return {
                'x': detection.get('x', 0.0),
                'y': detection.get('y', 0.0),
                'theta': detection.get('theta', 0.0)
            }
        
        # If not found in detections, try to infer from scene description
        scene_lower = self.scene_description.lower()
        
        # Look for object in scene description
        if object_name.lower() in scene_lower:
            # This is a simplified approach - in reality, this would use
            # spatial reasoning to determine object location
            return {'x': 0.0, 'y': 0.0, 'theta': 0.0}  # Placeholder
        
        return None

    def find_location_in_scene(self, location_name: str) -> Dict:
        """
        Find location in scene description
        """
        # This would implement spatial reasoning based on scene description
        # For this example, we'll use a simple keyword-based approach
        scene_lower = self.scene_description.lower()
        
        location_keywords = {
            'kitchen': ['kitchen', 'counter', 'refrigerator', 'microwave', 'sink'],
            'living room': ['sofa', 'tv', 'couch', 'coffee table'],
            'bedroom': ['bed', 'nightstand', 'wardrobe'],
            'office': ['desk', 'computer', 'laptop'],
            'dining room': ['table', 'dining', 'chairs']
        }
        
        if location_name in location_keywords:
            for keyword in location_keywords[location_name]:
                if keyword in scene_lower:
                    # Return a representative pose for this location
                    # In practice, this would come from semantic mapping
                    return self.known_locations.get(location_name, {'x': 0.0, 'y': 0.0, 'theta': 0.0})
        
        return None

    def execute_plan_step(self, step: Dict):
        """
        Execute a single plan step
        """
        action = step['action']
        target = step['target']
        description = step['description']
        
        self.get_logger().info(f'Executing plan step: {description}')
        
        # In practice, this would publish to appropriate execution nodes
        # For this example, we'll just log the action
        
        if action == 'navigate':
            if isinstance(target, dict) and 'x' in target:
                # Publish navigation goal
                goal_msg = PoseStamped()
                goal_msg.header.stamp = self.get_clock().now().to_msg()
                goal_msg.header.frame_id = 'map'
                
                goal_msg.pose.position.x = target['x']
                goal_msg.pose.position.y = target['y']
                goal_msg.pose.position.z = 0.0
                
                # Simple orientation (facing forward)
                goal_msg.pose.orientation.z = 0.0
                goal_msg.pose.orientation.w = 1.0
                
                self.goal_pub.publish(goal_msg)
        
        # Update status
        status_msg = String()
        status_msg.data = f'Executing: {description}'
        self.status_pub.publish(status_msg)


def main(args=None):
    rclpy.init(args=args)
    planner = HumanoidTaskPlanner()
    
    try:
        rclpy.spin(planner)
    except KeyboardInterrupt:
        print('Humanoid Task Planner shutting down')
    finally:
        planner.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Navigation System for Humanoid Robot

The navigation system handles safe movement of the humanoid robot to specified locations while avoiding obstacles.

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, PoseStamped, PoseWithCovarianceStamped
from sensor_msgs.msg import LaserScan, PointCloud2
from nav_msgs.msg import Odometry, Path
from std_msgs.msg import String
from action_msgs.msg import GoalStatus
from rclpy.action import ActionClient
from move_base_msgs.action import MoveBase
import numpy as np
import math
from scipy.spatial.transform import Rotation as R
import heapq

class HumanoidNavigationSystem(Node):
    """
    Navigation system for humanoid robot with obstacle avoidance
    """
    
    def __init__(self):
        super().__init__('humanoid_navigation')
        
        # Publishers
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.path_pub = self.create_publisher(Path, '/humanoid_path', 10)
        self.goal_pub = self.create_publisher(PoseStamped, '/move_base_simple/goal', 10)
        self.status_pub = self.create_publisher(String, '/navigation_status', 10)
        
        # Subscribers
        self.plan_sub = self.create_subscription(
            String, '/execution_plan', self.plan_callback, 10
        )
        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 10
        )
        self.odom_sub = self.create_subscription(
            Odometry, '/odom', self.odom_callback, 10
        )
        
        # Action client for navigation
        self.move_client = ActionClient(self, MoveBase, 'move_base')
        
        # Navigation state
        self.current_plan = None
        self.plan_step = 0
        self.robot_pose = {'x': 0.0, 'y': 0.0, 'theta': 0.0}
        self.scan_data = None
        self.is_moving = False
        
        # Navigation parameters
        self.linear_vel_max = 0.3  # Lower for humanoid safety
        self.angular_vel_max = 0.5
        self.arrival_threshold = 0.3  # meters
        self.rotation_threshold = 0.1  # radians
        self.obstacle_distance = 0.8  # meters
        
        self.get_logger().info('Humanoid Navigation System initialized')

    def plan_callback(self, msg):
        """Receive navigation plan and execute"""
        import json
        
        try:
            plan = json.loads(msg.data)
            navigate_steps = [step for step in plan if step.get('action') == 'navigate']
            
            if navigate_steps:
                # Execute the first navigation step
                for step in navigate_steps:
                    self.execute_navigation_step(step)
                    
        except json.JSONDecodeError:
            self.get_logger().error('Invalid plan format received')

    def scan_callback(self, msg):
        """Update with laser scan data for obstacle detection"""
        self.scan_data = {
            'ranges': np.array(msg.ranges),
            'angle_min': msg.angle_min,
            'angle_max': msg.angle_max,
            'angle_increment': msg.angle_increment
        }

    def odom_callback(self, msg):
        """Update with robot odometry data"""
        pose = msg.pose.pose
        
        # Extract position
        self.robot_pose['x'] = pose.position.x
        self.robot_pose['y'] = pose.position.y
        
        # Extract orientation (quaternion to euler)
        quat = [pose.orientation.x, pose.orientation.y, pose.orientation.z, pose.orientation.w]
        r = R.from_quat(quat)
        self.robot_pose['theta'] = r.as_euler('xyz')[2]  # Only yaw matters for 2D navigation

    def execute_navigation_step(self, step):
        """Execute a navigation step from the plan"""
        target = step['target']
        
        if isinstance(target, str) and target == 'user_location':
            # Navigate to user location (simplified as current position + offset)
            user_pose = {
                'x': self.robot_pose['x'] + 2.0,  # 2m in front of current position
                'y': self.robot_pose['y'],
                'theta': self.robot_pose['theta']
            }
        else:
            user_pose = target
        
        self.get_logger().info(f'Navigating to target: ({user_pose["x"]:.2f}, {user_pose["y"]:.2f})')
        
        # Publish status
        status_msg = String()
        status_msg.data = f'Navigating to target: ({user_pose["x"]:.2f}, {user_pose["y"]:.2f})'
        self.status_pub.publish(status_msg)
        
        # Navigate to target
        success = self.navigate_to_pose(user_pose)
        
        if success:
            self.get_logger().info('Navigation completed successfully')
            completion_msg = String()
            completion_msg.data = 'Navigation completed successfully'
            self.status_pub.publish(completion_msg)
        else:
            self.get_logger().warn('Navigation failed')
            failure_msg = String()
            failure_msg.data = 'Navigation failed - obstacle detected or other error'
            self.status_pub.publish(failure_msg)

    def navigate_to_pose(self, target_pose):
        """Navigate to a specific pose using proportional control with obstacle avoidance"""
        start_time = self.get_clock().now().nanoseconds / 1e9
        
        # Maximum navigation time (30 seconds to prevent infinite loops)
        max_nav_time = 30.0
        arrived = False
        
        while not arrived and rclpy.ok():
            # Check navigation timeout
            current_time = self.get_clock().now().nanoseconds / 1e9
            if current_time - start_time > max_nav_time:
                self.get_logger().warn('Navigation timeout reached')
                cmd = Twist()
                cmd.linear.x = 0.0
                cmd.angular.z = 0.0
                self.cmd_vel_pub.publish(cmd)
                return False
            
            # Calculate error to target
            dx = target_pose['x'] - self.robot_pose['x']
            dy = target_pose['y'] - self.robot_pose['y']
            distance_error = math.sqrt(dx**2 + dy**2)
            
            # Calculate target angle
            target_angle = math.atan2(dy, dx)
            angle_error = target_angle - self.robot_pose['theta']
            
            # Normalize angle error
            while angle_error > math.pi:
                angle_error -= 2 * math.pi
            while angle_error < -math.pi:
                angle_error += 2 * math.pi
            
            # Check if arrived
            if distance_error < self.arrival_threshold:
                arrived = True
                cmd = Twist()
                cmd.linear.x = 0.0
                cmd.angular.z = 0.0
                self.cmd_vel_pub.publish(cmd)
                return True
            
            # Check for obstacles
            if self.scan_data and self.is_obstacle_ahead():
                # Stop and try to find alternative path
                cmd = Twist()
                cmd.linear.x = 0.0
                cmd.angular.z = 0.0  # Stop
                self.cmd_vel_pub.publish(cmd)
                
                # Try to move around obstacle
                avoidance_cmd = self.avoid_obstacle()
                if avoidance_cmd:
                    self.cmd_vel_pub.publish(avoidance_cmd)
                    # Small delay to execute avoidance
                    import time
                    time.sleep(0.5)
                    continue
                else:
                    # Can't avoid obstacle, give up
                    return False
            else:
                # Calculate control commands
                cmd = Twist()
                
                # Linear velocity - proportional to distance with safety limits
                cmd.linear.x = min(self.linear_vel_max, max(0.1, distance_error * 0.4))
                
                # Angular velocity - proportional to angle error with safety limits
                cmd.angular.z = max(-self.angular_vel_max, 
                                   min(self.angular_vel_max, 
                                       angle_error * 1.0))
                
                # Publish command
                self.cmd_vel_pub.publish(cmd)
            
            # Small delay for control loop
            import time
            time.sleep(0.05)
        
        # Stop robot at the end
        cmd = Twist()
        cmd.linear.x = 0.0
        cmd.angular.z = 0.0
        self.cmd_vel_pub.publish(cmd)
        
        return arrived

    def is_obstacle_ahead(self):
        """Check if there are obstacles in front of the robot"""
        if not self.scan_data:
            return False
            
        # Check front 60-degree sector (30 degrees left and right of center)
        center_idx = len(self.scan_data['ranges']) // 2
        sector_size = len(self.scan_data['ranges']) // 12  # ~30 degrees each side
        
        front_sector = self.scan_data['ranges'][
            max(0, center_idx - sector_size//2) : 
            min(len(self.scan_data['ranges']), center_idx + sector_size//2)
        ]
        
        # Check for obstacles within navigation distance
        valid_ranges = [r for r in front_sector if not np.isnan(r) and r > 0.05]
        if valid_ranges:
            min_range = min(valid_ranges)
            return min_range < self.obstacle_distance
        
        return False

    def avoid_obstacle(self):
        """Generate command to avoid obstacle"""
        if not self.scan_data:
            return None
        
        # Find the clearest direction to move
        ranges = self.scan_data['ranges']
        angle_increment = self.scan_data['angle_increment']
        
        # Check left and right sectors for clear paths
        center_idx = len(ranges) // 2
        sector_size = len(ranges) // 8  # 45-degree sectors
        
        # Left sector (45 degrees left)
        left_sector = ranges[max(0, center_idx - sector_size) : center_idx]
        left_clear = all(r > self.obstacle_distance for r in left_sector if not np.isnan(r))
        
        # Right sector (45 degrees right)
        right_sector = ranges[center_idx : min(len(ranges), center_idx + sector_size)]
        right_clear = all(r > self.obstacle_distance for r in right_sector if not np.isnan(r))
        
        cmd = Twist()
        
        if left_clear and right_clear:
            # Choose direction with more clearance
            left_avg = np.mean([r for r in left_sector if not np.isnan(r) and r > 0])
            right_avg = np.mean([r for r in right_sector if not np.isnan(r) and r > 0])
            
            if left_avg > right_avg:
                cmd.angular.z = 0.3  # Turn left
            else:
                cmd.angular.z = -0.3  # Turn right
        elif left_clear:
            cmd.angular.z = 0.3  # Turn left
        elif right_clear:
            cmd.angular.z = -0.3  # Turn right
        else:
            # No clear direction, try to move backward slightly
            cmd.linear.x = -0.2  # Move backward
            cmd.angular.z = 0.0
        
        return cmd


def main(args=None):
    rclpy.init(args=args)
    navigator = HumanoidNavigationSystem()
    
    try:
        rclpy.spin(navigator)
    except KeyboardInterrupt:
        print('Humanoid Navigation System shutting down')
    finally:
        # Stop robot if it was moving
        cmd = Twist()
        cmd.linear.x = 0.0
        cmd.angular.z = 0.0
        navigator.cmd_vel_pub.publish(cmd)
        
        navigator.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Object Detection and Localization System

The perception system detects and localizes objects for manipulation.

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CameraInfo
from vision_msgs.msg import Detection2DArray, ObjectHypothesisWithPose
from std_msgs.msg import String
from geometry_msgs.msg import Point32
import numpy as np
from cv_bridge import CvBridge
import json

class HumanoidObjectDetection(Node):
    """
    Object detection and localization for humanoid robot
    """
    
    def __init__(self):
        super().__init__('humanoid_object_detection')
        
        # ROS 2 interfaces
        self.bridge = CvBridge()
        
        # Publishers
        self.detection_pub = self.create_publisher(Detection2DArray, '/object_detections', 10)
        self.scene_desc_pub = self.create_publisher(String, '/scene_description', 10)
        self.status_pub = self.create_publisher(String, '/detection_status', 10)
        
        # Subscribers
        self.image_sub = self.create_subscription(
            Image, '/camera/image_rect_color', self.image_callback, 10
        )
        self.info_sub = self.create_subscription(
            CameraInfo, '/camera/camera_info', self.info_callback, 10
        )
        
        # Detection state
        self.camera_info = None
        self.object_classes = [
            'person', 'bottle', 'cup', 'fork', 'knife', 'spoon', 'bowl', 'banana',
            'apple', 'sandwich', 'orange', 'broccoli', 'carrot', 'hot dog', 'pizza',
            'donut', 'chair', 'couch', 'potted plant', 'bed', 'dining table', 'toilet',
            'tv', 'laptop', 'mouse', 'remote', 'keyboard', 'cell phone', 'microwave',
            'oven', 'toaster', 'sink', 'refrigerator', 'book', 'clock', 'vase', 'scissors'
        ]
        
        # Detected objects cache
        self.detected_objects = {}
        
        self.get_logger().info('Humanoid Object Detection initialized')

    def info_callback(self, msg):
        """Process camera calibration information"""
        self.camera_info = {
            'K': np.array(msg.k).reshape(3, 3),
            'width': msg.width,
            'height': msg.height
        }

    def image_callback(self, msg):
        """Process incoming camera image for object detection"""
        try:
            # Convert ROS image to OpenCV format
            cv_image = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
            
            # Perform object detection (simulated)
            detections = self.detect_objects(cv_image)
            
            # Update detected objects cache
            self.detected_objects = {det['class']: det for det in detections}
            
            # Generate scene description
            scene_description = self.generate_scene_description(detections, cv_image.shape)
            
            # Publish results
            self.publish_detections(detections, msg.header)
            self.scene_desc_pub.publish(String(data=scene_description))
            
            # Publish status
            status_msg = String()
            status_msg.data = f'Detected {len(detections)} objects: {", ".join([d["class"] for d in detections])}'
            self.status_pub.publish(status_msg)
            
            self.get_logger().debug(f'Detected objects: {[d["class"] for d in detections]}')
            
        except Exception as e:
            self.get_logger().error(f'Error processing image: {e}')

    def detect_objects(self, image):
        """Simulate object detection in image"""
        # In practice, this would use a trained object detection model
        # For this example, we'll simulate detections
        
        height, width = image.shape[:2]
        detections = []
        
        # Simulate detecting random objects
        num_objects = np.random.randint(2, 6)
        
        for i in range(num_objects):
            obj_class = np.random.choice(self.object_classes)
            
            # Random position and size
            x = np.random.randint(50, width - 100)
            y = np.random.randint(50, height - 100)
            w = np.random.randint(30, 150)
            h = np.random.randint(30, 150)
            
            # Make sure bounding box is within image bounds
            x2 = min(width - 1, x + w)
            y2 = min(height - 1, y + h)
            x = max(0, x)
            y = max(0, y)
            
            # Calculate 3D position using camera info (simplified)
            if self.camera_info:
                # Simple depth estimation based on object size
                # In reality, this would use stereo vision or depth sensor
                depth = 2.0  # meters (simplified assumption)
                
                # Convert 2D image coordinates to 3D world coordinates
                center_x = (x + x2) / 2
                center_y = (y + y2) / 2
                
                # Use camera intrinsic parameters to convert to world coordinates
                K = self.camera_info['K']
                world_x = (center_x - K[0, 2]) * depth / K[0, 0]
                world_y = (center_y - K[1, 2]) * depth / K[1, 1]
            else:
                world_x, world_y = 0.0, 0.0
            
            detection = {
                'class': obj_class,
                'bbox': (x, y, x2, y2),
                'confidence': np.random.uniform(0.6, 0.95),
                'position': {
                    'x': float(world_x),
                    'y': float(world_y),
                    'z': 0.0  # Simplified 2D position
                },
                'size': self.get_size_description(w, h)
            }
            
            detections.append(detection)
        
        return detections

    def get_size_description(self, width, height):
        """Generate size description for object"""
        avg_size = (width + height) / 2
        if avg_size < 50:
            return "small"
        elif avg_size < 150:
            return "medium"
        else:
            return "large"

    def generate_scene_description(self, detections, image_shape):
        """Generate natural language description of the scene"""
        height, width = image_shape[:2]
        
        description_parts = [
            f"The scene is captured at {width}x{height} resolution. "
        ]
        
        if not detections:
            description_parts.append("No objects are clearly visible in the scene.")
        else:
            # Group objects by type
            objects_by_type = {}
            for det in detections:
                obj_type = det['class']
                if obj_type not in objects_by_type:
                    objects_by_type[obj_type] = []
                objects_by_type[obj_type].append(det)
            
            # Describe each object type
            for obj_type, obj_list in objects_by_type.items():
                if len(obj_list) == 1:
                    obj = obj_list[0]
                    description_parts.append(
                        f"There is a {obj['size']} {obj_type} located at "
                        f"({obj['position']['x']:.2f}, {obj['position']['y']:.2f}) meters. "
                    )
                else:
                    description_parts.append(
                        f"There are {len(obj_list)} {obj_type}s in the scene. "
                    )
        
        return "".join(description_parts)

    def publish_detections(self, detections, header):
        """Publish detection results in standard format"""
        detection_array = Detection2DArray()
        detection_array.header = header
        
        for det in detections:
            detection_msg = Detection2D()
            detection_msg.header = header
            
            # Set bounding box
            bbox = det['bbox']
            detection_msg.bbox.size_x = bbox[2] - bbox[0]
            detection_msg.bbox.size_y = bbox[3] - bbox[1]
            detection_msg.bbox.center.x = (bbox[0] + bbox[2]) / 2
            detection_msg.bbox.center.y = (bbox[1] + bbox[3]) / 2
            
            # Set detection results
            hypothesis = ObjectHypothesisWithPose()
            hypothesis.id = det['class']
            hypothesis.score = det['confidence']
            detection_msg.results.append(hypothesis)
            
            detection_array.detections.append(detection_msg)
        
        self.detection_pub.publish(detection_array)

    def get_object_location(self, object_name):
        """Get location of a specific object"""
        if object_name in self.detected_objects:
            return self.detected_objects[object_name]['position']
        return None

    def get_object_description(self, object_name):
        """Get detailed description of a specific object"""
        if object_name in self.detected_objects:
            obj = self.detected_objects[object_name]
            return {
                'class': obj['class'],
                'position': obj['position'],
                'size': obj['size'],
                'confidence': obj['confidence'],
                'bbox': obj['bbox']
            }
        return None


def main(args=None):
    rclpy.init(args=args)
    detector = HumanoidObjectDetection()
    
    try:
        rclpy.spin(detector)
    except KeyboardInterrupt:
        print('Humanoid Object Detection shutting down')
    finally:
        detector.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Manipulation System for Humanoid Robot

The manipulation system handles object grasping and placement.

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Pose, Point, Quaternion
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from action_msgs.msg import GoalStatus
from rclpy.action import ActionClient
from control_msgs.action import FollowJointTrajectory
import numpy as np
import math
import json

class HumanoidManipulationSystem(Node):
    """
    Manipulation system for humanoid robot object grasping and placement
    """
    
    def __init__(self):
        super().__init__('humanoid_manipulation')
        
        # Publishers
        self.joint_traj_pub = self.create_publisher(JointTrajectory, '/joint_trajectory', 10)
        self.status_pub = self.create_publisher(String, '/manipulation_status', 10)
        self.gripper_pub = self.create_publisher(String, '/gripper_command', 10)
        
        # Subscribers
        self.plan_sub = self.create_subscription(
            String, '/execution_plan', self.plan_callback, 10
        )
        self.object_sub = self.create_subscription(
            String, '/object_detections', self.object_callback, 10
        )
        self.joint_sub = self.create_subscription(
            JointState, '/joint_states', self.joint_callback, 10
        )
        
        # Action client for joint control
        self.trajectory_client = ActionClient(self, FollowJointTrajectory, 'joint_trajectory_controller/follow_joint_trajectory')
        
        # Manipulation state
        self.current_plan = None
        self.joint_states = {}
        self.detected_objects = {}
        
        # Robot arm parameters (simplified 3-DOF arm)
        self.arm_joints = ['shoulder_pan_joint', 'shoulder_lift_joint', 'elbow_joint']
        self.gripper_joint = 'gripper_joint'
        
        # Arm configuration
        self.arm_home_pose = [0.0, 0.0, 0.0]  # [pan, lift, elbow]
        self.default_gripper_pos = 0.02  # Open position
        
        self.get_logger().info('Humanoid Manipulation System initialized')

    def plan_callback(self, msg):
        """Process manipulation plans from task planner"""
        try:
            plan = json.loads(msg.data)
            manip_steps = [step for step in plan if step.get('action') in ['manipulate', 'pick_up', 'put_down']]
            
            if manip_steps:
                for step in manip_steps:
                    self.execute_manipulation_step(step)
        except json.JSONDecodeError:
            self.get_logger().error('Invalid plan format received')

    def object_callback(self, msg):
        """Update with object detection information"""
        try:
            self.detected_objects = json.loads(msg.data)
        except json.JSONDecodeError:
            self.get_logger().warn('Invalid object detection format')

    def joint_callback(self, msg):
        """Update with current joint states"""
        for name, pos in zip(msg.name, msg.position):
            self.joint_states[name] = pos

    def execute_manipulation_step(self, step):
        """Execute a manipulation step from the plan"""
        target = step['target']
        description = step['description']
        
        self.get_logger().info(f'Executing manipulation: {description}')
        
        # Publish status
        status_msg = String()
        status_msg.data = f'Executing: {description}'
        self.status_pub.publish(status_msg)
        
        if target == 'release' or 'put down' in description.lower():
            # Execute placement action
            success = self.execute_placement()
        elif target in self.detected_objects or 'pick up' in description.lower():
            # Execute grasping action
            success = self.execute_grasping(target)
        else:
            # Unknown manipulation action
            self.get_logger().warn(f'Unknown manipulation target: {target}')
            success = False
        
        if success:
            completion_msg = String()
            completion_msg.data = f'Manipulation completed: {description}'
            self.status_pub.publish(completion_msg)
        else:
            failure_msg = String()
            failure_msg.data = f'Manipulation failed: {description}'
            self.status_pub.publish(failure_msg)

    def execute_grasping(self, object_name):
        """Execute grasping of a specific object"""
        # Get object position
        obj_info = self.get_object_info(object_name)
        if not obj_info:
            self.get_logger().warn(f'Object not found: {object_name}')
            return False
        
        object_pos = obj_info['position']
        
        self.get_logger().info(f'Approaching object {object_name} at position ({object_pos["x"]:.2f}, {object_pos["y"]:.2f}, {object_pos["z"]:.2f})')
        
        # Plan approach trajectory
        approach_success = self.move_arm_to_approach(object_pos)
        if not approach_success:
            return False
        
        # Move gripper down to object
        grasp_success = self.move_arm_to_grasp(object_pos)
        if not grasp_success:
            return False
        
        # Close gripper to grasp object
        self.close_gripper()
        
        # Lift object slightly
        lift_success = self.lift_object()
        
        return lift_success

    def execute_placement(self):
        """Execute object placement"""
        # Move arm to placement position (simplified to default location)
        placement_pos = {'x': 0.5, 'y': 0.0, 'z': 0.8}  # Place in front, at table height
        
        # Move arm to placement position
        place_success = self.move_arm_to_place(placement_pos)
        if not place_success:
            return False
        
        # Open gripper to release object
        self.open_gripper()
        
        # Retract arm
        retract_success = self.retract_arm()
        
        return retract_success

    def move_arm_to_approach(self, object_pos):
        """Move arm to approach position near object"""
        # Calculate approach position (slightly above and away from object)
        approach_pos = {
            'x': object_pos['x'],
            'y': object_pos['y'],
            'z': object_pos['z'] + 0.2  # 20cm above object
        }
        
        # Convert position to joint angles (simplified inverse kinematics)
        joint_angles = self.calculate_joint_angles(approach_pos)
        
        if joint_angles:
            self.get_logger().info(f'Moving arm to approach position with joints: {joint_angles}')
            return self.move_joints(joint_angles)
        
        return False

    def move_arm_to_grasp(self, object_pos):
        """Move arm down to grasp object"""
        # Calculate grasp position (at object height)
        grasp_pos = {
            'x': object_pos['x'],
            'y': object_pos['y'],
            'z': object_pos['z'] + 0.05  # 5cm above surface
        }
        
        # Convert position to joint angles
        joint_angles = self.calculate_joint_angles(grasp_pos)
        
        if joint_angles:
            self.get_logger().info(f'Moving arm to grasp position with joints: {joint_angles}')
            return self.move_joints(joint_angles)
        
        return False

    def move_arm_to_place(self, placement_pos):
        """Move arm to placement position"""
        joint_angles = self.calculate_joint_angles(placement_pos)
        
        if joint_angles:
            self.get_logger().info(f'Moving arm to placement position with joints: {joint_angles}')
            return self.move_joints(joint_angles)
        
        return False

    def lift_object(self):
        """Lift object after grasping"""
        # Current joint positions
        current_joints = [self.joint_states.get(j, 0.0) for j in self.arm_joints]
        
        # Modify lift joint to raise arm
        lift_joints = current_joints.copy()
        lift_joints[1] += 0.2  # Lift shoulder slightly
        
        return self.move_joints(lift_joints)

    def retract_arm(self):
        """Retract arm back to home position"""
        return self.move_joints(self.arm_home_pose)

    def close_gripper(self):
        """Close gripper to grasp object"""
        cmd_msg = String()
        cmd_msg.data = 'close'
        self.gripper_pub.publish(cmd_msg)
        
        self.get_logger().info('Gripper closed')
        
        # Wait briefly for gripper to close
        import time
        time.sleep(0.5)

    def open_gripper(self):
        """Open gripper to release object"""
        cmd_msg = String()
        cmd_msg.data = 'open'
        self.gripper_pub.publish(cmd_msg)
        
        self.get_logger().info('Gripper opened')
        
        # Wait briefly for gripper to open
        import time
        time.sleep(0.5)

    def calculate_joint_angles(self, target_pos):
        """
        Simplified inverse kinematics to calculate joint angles for target position
        This is a very simplified model for demonstration
        """
        # Simplified 3-DOF arm IK (shoulder pan, shoulder lift, elbow)
        # This is a basic kinematic model - real implementation would be more complex
        
        x, y, z = target_pos['x'], target_pos['y'], target_pos['z']
        
        # Calculate distance from base to target in XY plane
        dist_xy = math.sqrt(x**2 + y**2)
        
        # Calculate shoulder pan angle
        shoulder_pan = math.atan2(y, x)
        
        # Calculate distance from shoulder to target
        shoulder_to_target = math.sqrt(dist_xy**2 + (z - 1.0)**2)  # Assuming shoulder height of 1m
        
        # Assuming simplified arm with 2 segments of length 0.5m each
        upper_arm_len = 0.5
        lower_arm_len = 0.5
        
        # Calculate elbow angle using law of cosines
        # c^2 = a^2 + b^2 - 2ab*cos(C)
        # cos(C) = (a^2 + b^2 - c^2) / (2ab)
        cos_elbow = (upper_arm_len**2 + lower_arm_len**2 - shoulder_to_target**2) / (2 * upper_arm_len * lower_arm_len)
        
        # Clamp to valid range
        cos_elbow = max(-1, min(1, cos_elbow))
        elbow_angle = math.pi - math.acos(cos_elbow)
        
        # Calculate shoulder lift angle
        # First, angle of the line from shoulder to target
        alpha = math.atan2(z - 1.0, dist_xy)  # 1.0 is shoulder height
        
        # Then, angle contribution from arm geometry
        cos_beta = (upper_arm_len**2 + shoulder_to_target**2 - lower_arm_len**2) / (2 * upper_arm_len * shoulder_to_target)
        cos_beta = max(-1, min(1, cos_beta))
        beta = math.acos(cos_beta)
        
        shoulder_lift = alpha + beta
        
        return [shoulder_pan, shoulder_lift, elbow_angle]

    def move_joints(self, joint_positions):
        """Move arm joints to specified positions"""
        if len(joint_positions) != len(self.arm_joints):
            self.get_logger().error('Incorrect number of joint positions provided')
            return False
        
        # Create joint trajectory message
        traj_msg = JointTrajectory()
        traj_msg.header.stamp = self.get_clock().now().to_msg()
        traj_msg.header.frame_id = 'base_link'
        traj_msg.joint_names = self.arm_joints
        
        # Create trajectory point
        point = JointTrajectoryPoint()
        point.positions = joint_positions
        point.velocities = [0.0] * len(joint_positions)  # Start and end at zero velocity
        point.accelerations = [0.0] * len(joint_positions)
        point.time_from_start.sec = 2  # 2 seconds to reach target
        
        traj_msg.points.append(point)
        
        # Publish trajectory
        self.joint_traj_pub.publish(traj_msg)
        
        self.get_logger().info(f'Published joint trajectory: {joint_positions}')
        
        # In a real system, we would wait for trajectory execution completion
        # For this example, we'll simulate a delay
        import time
        time.sleep(2.0)
        
        # Update joint states to target positions
        for joint, pos in zip(self.arm_joints, joint_positions):
            self.joint_states[joint] = pos
        
        return True

    def get_object_info(self, object_name):
        """Get information about a detected object"""
        # This would interface with object detection system
        # For simulation, we'll return a sample object
        return {
            'class': object_name,
            'position': {'x': 0.3, 'y': 0.2, 'z': 0.1},  # Sample position
            'size': 'medium',
            'confidence': 0.85
        }


def main(args=None):
    rclpy.init(args=args)
    manipulator = HumanoidManipulationSystem()
    
    try:
        rclpy.spin(manipulator)
    except KeyboardInterrupt:
        print('Humanoid Manipulation System shutting down')
    finally:
        manipulator.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Complete Integration: Humanoid Robot System

Here's the complete integration of all components:

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import Image, LaserScan
from geometry_msgs.msg import Twist
import threading
import time
import json

class CompleteHumanoidSystem(Node):
    """
    Complete integration of humanoid robot system:
    Commands → Planning → Navigation → Detection → Manipulation
    """
    
    def __init__(self):
        super().__init__('complete_humanoid_system')
        
        # Publishers
        self.system_status_pub = self.create_publisher(String, '/humanoid_system_status', 10)
        
        # Subscribers
        self.voice_sub = self.create_subscription(
            String, '/robot_commands', self.voice_callback, 10
        )
        self.plan_status_sub = self.create_subscription(
            String, '/planner_status', self.plan_status_callback, 10
        )
        self.nav_status_sub = self.create_subscription(
            String, '/navigation_status', self.nav_status_callback, 10
        )
        self.manip_status_sub = self.create_subscription(
            String, '/manipulation_status', self.manip_status_callback, 10
        )
        self.detection_status_sub = self.create_subscription(
            String, '/detection_status', self.detection_status_callback, 10
        )
        
        # System state
        self.system_state = 'idle'  # idle, processing, executing, completed, error
        self.current_task = None
        self.execution_history = []
        
        # Start system monitoring
        self.monitor_thread = threading.Thread(target=self.system_monitor, daemon=True)
        self.monitor_thread.start()
        
        self.get_logger().info('Complete Humanoid System initialized')

    def voice_callback(self, msg):
        """Handle incoming voice commands - the start of the pipeline"""
        command = msg.data
        self.get_logger().info(f'Voice command received: {command}')
        
        # Update system state
        self.system_state = 'processing'
        self.current_task = command
        
        # Publish system status
        status_msg = String()
        status_msg.data = f'Starting to process command: {command}'
        self.system_status_pub.publish(status_msg)
        
        self.get_logger().info(f'System transitioning to processing state for: {command}')

    def plan_status_callback(self, msg):
        """Handle planning status updates"""
        status = msg.data
        self.get_logger().info(f'Planning status: {status}')
        
        if 'Generated plan' in status:
            self.get_logger().info('Plan generated, system ready for execution')
        elif 'Failed to generate' in status:
            self.get_logger().error('Planning failed, system in error state')
            self.system_state = 'error'
            self.report_system_error('Planning failed to generate valid plan')

    def nav_status_callback(self, msg):
        """Handle navigation status updates"""
        status = msg.data
        self.get_logger().info(f'Navigation status: {status}')
        
        if 'Navigation completed successfully' in status:
            self.get_logger().info('Navigation completed, moving to next phase')
        elif 'Navigation failed' in status:
            self.get_logger().error('Navigation failed')
            self.system_state = 'error'
            self.report_system_error('Navigation failed to reach target')

    def manip_status_callback(self, msg):
        """Handle manipulation status updates"""
        status = msg.data
        self.get_logger().info(f'Manipulation status: {status}')
        
        if 'Manipulation completed' in status:
            self.system_state = 'completed'
            self.get_logger().info('Task completed successfully')
            self.execution_history.append({
                'task': self.current_task,
                'status': 'completed',
                'timestamp': time.time()
            })
            
            # Publish completion status
            completion_msg = String()
            completion_msg.data = f'Task completed: {self.current_task}'
            self.system_status_pub.publish(completion_msg)
        elif 'Manipulation failed' in status:
            self.system_state = 'error'
            self.get_logger().error('Manipulation failed')
            self.report_system_error('Manipulation failed to grasp/place object')

    def detection_status_callback(self, msg):
        """Handle detection status updates"""
        status = msg.data
        self.get_logger().debug(f'Detection status: {status}')

    def system_monitor(self):
        """Monitor and manage system state"""
        while rclpy.ok():
            # Monitor system state
            if self.system_state == 'idle':
                self.get_logger().debug('System idle - waiting for commands')
            elif self.system_state == 'processing':
                self.get_logger().info('System processing command')
            elif self.system_state == 'executing':
                self.get_logger().info('System executing task')
            elif self.system_state == 'completed':
                self.get_logger().info('Task completed, returning to idle')
                self.system_state = 'idle'
                self.current_task = None
            elif self.system_state == 'error':
                self.get_logger().error('System in error state')
                time.sleep(1.0)  # Short delay before returning to idle
                self.system_state = 'idle'
            
            # Report system status periodically
            status_msg = String()
            status_msg.data = f'System state: {self.system_state}, current task: {self.current_task}'
            self.system_status_pub.publish(status_msg)
            
            time.sleep(1.0)

    def report_system_error(self, error_msg):
        """Report system error and reset state"""
        self.get_logger().error(f'System error: {error_msg}')
        
        # Publish error status
        error_status = String()
        error_status.data = f'ERROR: {error_msg}'
        self.system_status_pub.publish(error_status)
        
        # Add to execution history
        if self.current_task:
            self.execution_history.append({
                'task': self.current_task,
                'status': 'error',
                'error': error_msg,
                'timestamp': time.time()
            })
        
        # Reset for next task
        self.current_task = None

    def get_system_status(self):
        """Get current system status"""
        return {
            'state': self.system_state,
            'current_task': self.current_task,
            'history_count': len(self.execution_history)
        }

    def destroy_node(self):
        """Clean up before shutdown"""
        self.get_logger().info('Shutting down complete humanoid system')
        
        # Log final status
        self.get_logger().info(f'Execution history: {len(self.execution_history)} tasks attempted')
        
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    humanoid_system = CompleteHumanoidSystem()
    
    try:
        rclpy.spin(humanoid_system)
    except KeyboardInterrupt:
        print('Complete Humanoid System shutting down')
    finally:
        humanoid_system.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Exercise: Implement a Complete Humanoid Task

Implement a complete humanoid robot task that demonstrates the full pipeline from command processing to object manipulation:

1. Create a user interface that accepts voice commands like "Bring me the red water bottle from the kitchen"
2. Implement the command parsing system to extract intent (bring), object (red water bottle), and location (kitchen)
3. Develop a scene understanding system that can identify the kitchen area and locate the red water bottle
4. Create a navigation system that can safely move the humanoid robot to the kitchen
5. Implement object detection and grasping for the specific object
6. Develop a manipulation system that can pick up the object and bring it back to the user

Your implementation should handle potential failures gracefully:
- What if the object is not found?
- What if the robot cannot reach the object?
- What if navigation is blocked by obstacles?
- What if the user is not where expected?

Document your approach to error handling and system recovery, and demonstrate how your humanoid robot can successfully complete the task under various conditions.

### Summary

The complete humanoid robot project demonstrates the integration of all Physical AI concepts into a functional system capable of processing natural language commands and executing complex tasks. The pipeline from command processing through planning, navigation, detection, and manipulation represents the full spectrum of Physical AI capabilities. This integrated approach enables humanoid robots to operate effectively in human environments, understanding natural language instructions and performing physical tasks with precision and safety. The success of such systems depends on seamless coordination between perception, planning, and action systems, highlighting the importance of the foundational concepts covered throughout this book.