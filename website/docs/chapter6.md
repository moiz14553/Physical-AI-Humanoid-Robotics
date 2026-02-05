---
sidebar_position: 7
---
<!--
This chapter follows:
Physical AI & Humanoid Robotics – AI-Native Textbook Constitution v1.0.1
-->
# Chapter 6 — Vision-Language-Action (VLA)

## Whisper Voice Commands, LLM Planning, and Converting Text Commands to Robot Actions

### Overview

Vision-Language-Action (VLA) represents the integration of perception, language understanding, and physical action in Physical AI systems. This paradigm enables humans to interact with robots using natural language while the robot understands its environment and executes complex tasks. VLA systems bridge the gap between high-level human instructions and low-level robot control, creating intuitive interfaces for robot operation.

The VLA approach combines three critical components:
- **Vision**: Understanding the visual environment through cameras, LiDAR, and other sensors
- **Language**: Processing human instructions and generating appropriate responses
- **Action**: Executing motor commands to manipulate objects or navigate spaces

This integration allows robots to perform complex tasks based on natural language commands, making them accessible to non-technical users.

```
VLA System Architecture:

┌─────────────────┐    └─────────────────┐    ┌─────────────────┐
│   HUMAN         │    │   VISION        │    │   ACTION        │
│   LANGUAGE      │───▶│   PROCESSING    │───▶│   EXECUTION     │
│   INPUT         │    │   (Perception)  │    │   (Manipulation │
│                 │    │                 │    │    & Navigation)│
│ • "Pick up      │    │ • Object        │    │ • Low-level     │
│   the red box"  │    │   detection     │    │   control       │
│ • "Go to the    │    │ • Scene         │    │ • Motion        │
│   kitchen"      │    │   understanding │    │   planning      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              ▲
                              │
                              ▼
                    ┌─────────────────────────┐
                    │        LLM PLANNING     │
                    │    (Task Decomposition) │
                    │                         │
                    │ • High-level planning   │
                    │ • Action sequencing     │
                    │ • Constraint checking   │
                    │ • Failure recovery      │
                    └─────────────────────────┘
```

### Vision Processing for VLA Systems

Vision processing in VLA systems must interpret the environment in ways that support language-guided action. Unlike traditional computer vision that focuses on object classification or detection, VLA vision systems must understand spatial relationships, affordances, and the context of human instructions.

#### Vision Models for VLA

Modern VLA systems utilize large vision-language models that can understand both visual content and textual descriptions simultaneously:

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CameraInfo
from geometry_msgs.msg import PoseStamped
from vision_msgs.msg import Detection2DArray, ObjectHypothesisWithPose
from std_msgs.msg import String
import numpy as np
from cv_bridge import CvBridge
import torch
import torchvision.transforms as T
from PIL import Image as PILImage

class VLAVisionProcessor(Node):
    """
    Vision processing node for VLA systems
    Processes visual input and relates it to language instructions
    """
    
    def __init__(self):
        super().__init__('vla_vision_processor')
        
        # ROS 2 interfaces
        self.bridge = CvBridge()
        self.image_sub = self.create_subscription(
            Image, '/camera/image_rect_color', self.image_callback, 10
        )
        self.info_sub = self.create_subscription(
            CameraInfo, '/camera/camera_info', self.info_callback, 10
        )
        
        # Publishers
        self.detection_pub = self.create_publisher(Detection2DArray, '/vla_detections', 10)
        self.scene_desc_pub = self.create_publisher(String, '/scene_description', 10)
        
        # Vision processing state
        self.camera_info = None
        self.transform = T.Compose([
            T.Resize((224, 224)),
            T.ToTensor(),
            T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
        
        # Simulated vision-language model (in practice, this would be a trained model)
        self.object_classes = [
            'person', 'bottle', 'cup', 'chair', 'table', 'sofa', 'bed', 
            'toilet', 'tv', 'laptop', 'mouse', 'remote', 'keyboard', 
            'cell phone', 'microwave', 'oven', 'toaster', 'sink', 
            'refrigerator', 'book', 'clock', 'vase', 'scissors', 
            'teddy bear', 'hair drier', 'toothbrush', 'box', 'cabinet'
        ]
        
        self.get_logger().info('VLA Vision Processor initialized')

    def info_callback(self, msg):
        """Process camera calibration information"""
        self.camera_info = {
            'K': np.array(msg.k).reshape(3, 3),
            'width': msg.width,
            'height': msg.height
        }

    def image_callback(self, msg):
        """Process incoming camera image"""
        try:
            # Convert ROS image to OpenCV format
            cv_image = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
            
            # Process image for VLA understanding
            detections = self.detect_objects_and_context(cv_image)
            
            # Generate scene description
            scene_description = self.describe_scene(detections, cv_image.shape)
            
            # Publish results
            self.publish_detections(detections, msg.header)
            self.scene_desc_pub.publish(String(data=scene_description))
            
            self.get_logger().debug(f'Detected {len(detections)} objects')
            
        except Exception as e:
            self.get_logger().error(f'Error processing image: {e}')

    def detect_objects_and_context(self, image):
        """Detect objects and their spatial context"""
        # In practice, this would use a trained vision model
        # For demonstration, we'll simulate object detection
        
        height, width = image.shape[:2]
        detections = []
        
        # Simulate detecting several objects
        for i in range(np.random.randint(3, 8)):
            # Random object properties
            obj_class = np.random.choice(self.object_classes)
            x = np.random.randint(50, width - 100)
            y = np.random.randint(50, height - 100)
            w = np.random.randint(30, 150)
            h = np.random.randint(30, 150)
            
            # Calculate spatial relationships
            center_x, center_y = x + w//2, y + h//2
            position_desc = self.get_position_description(center_x, center_y, width, height)
            
            detection = {
                'class': obj_class,
                'bbox': (x, y, x + w, y + h),
                'confidence': np.random.uniform(0.6, 0.95),
                'position': position_desc,
                'size': self.get_size_description(w, h)
            }
            
            detections.append(detection)
        
        return detections

    def get_position_description(self, x, y, img_width, img_height):
        """Generate natural language description of position"""
        # Determine horizontal position
        if x < img_width * 0.33:
            horizontal = "left"
        elif x > img_width * 0.67:
            horizontal = "right"
        else:
            horizontal = "center"
        
        # Determine vertical position
        if y < img_height * 0.33:
            vertical = "top"
        elif y > img_height * 0.67:
            vertical = "bottom"
        else:
            vertical = "middle"
        
        return f"{horizontal} {vertical}"

    def get_size_description(self, width, height):
        """Generate natural language description of size"""
        avg_size = (width + height) / 2
        if avg_size < 50:
            return "small"
        elif avg_size < 100:
            return "medium"
        else:
            return "large"

    def describe_scene(self, detections, image_shape):
        """Generate natural language description of the scene"""
        height, width = image_shape[:2]
        
        description_parts = [f"Scene captured with dimensions {width}x{height} pixels."]
        
        # Organize by position
        positions = {}
        for det in detections:
            pos = det['position']
            if pos not in positions:
                positions[pos] = []
            positions[pos].append(det)
        
        # Generate positional descriptions
        for position, objects in positions.items():
            obj_names = [f"{obj['size']} {obj['class']}" for obj in objects]
            if len(obj_names) == 1:
                description_parts.append(f"There is a {obj_names[0]} in the {position} of the scene.")
            else:
                description_parts.append(f"There are {len(obj_names)} objects in the {position} of the scene: {', '.join(obj_names)}.")
        
        # Add spatial relationships
        if len(detections) > 1:
            # Find relative positions
            first_obj = detections[0]
            second_obj = detections[1]
            
            # Calculate relative position
            first_center = ((first_obj['bbox'][0] + first_obj['bbox'][2]) / 2,
                           (first_obj['bbox'][1] + first_obj['bbox'][3]) / 2)
            second_center = ((second_obj['bbox'][0] + second_obj['bbox'][2]) / 2,
                            (second_obj['bbox'][1] + second_obj['bbox'][3]) / 2)
            
            rel_x = second_center[0] - first_center[0]
            rel_y = second_center[1] - first_center[1]
            
            if abs(rel_x) > abs(rel_y):  # Horizontal relationship dominates
                if rel_x > 0:
                    description_parts.append(f"The {second_obj['class']} is to the right of the {first_obj['class']}.")
                else:
                    description_parts.append(f"The {second_obj['class']} is to the left of the {first_obj['class']}.")
            else:  # Vertical relationship dominates
                if rel_y > 0:
                    description_parts.append(f"The {second_obj['class']} is below the {first_obj['class']}.")
                else:
                    description_parts.append(f"The {second_obj['class']} is above the {first_obj['class']}.")
        
        return " ".join(description_parts)

    def publish_detections(self, detections, header):
        """Publish detection results in standard format"""
        detection_array = Detection2DArray()
        detection_array.header = header
        
        for det in detections:
            detection = Detection2D()
            detection.header = header
            
            # Set bounding box
            bbox = det['bbox']
            detection.bbox.size_x = bbox[2] - bbox[0]
            detection.bbox.size_y = bbox[1] - bbox[3]
            detection.bbox.center.x = (bbox[0] + bbox[2]) / 2
            detection.bbox.center.y = (bbox[1] + bbox[3]) / 2
            
            # Set class and confidence
            hypothesis = ObjectHypothesisWithPose()
            hypothesis.id = det['class']
            hypothesis.score = det['confidence']
            detection.results.append(hypothesis)
            
            detection_array.detections.append(detection)
        
        self.detection_pub.publish(detection_array)


def main(args=None):
    rclpy.init(args=args)
    vision_processor = VLAVisionProcessor()
    
    try:
        rclpy.spin(vision_processor)
    except KeyboardInterrupt:
        print('VLA Vision Processor shutting down')
    finally:
        vision_processor.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Whisper for Voice Command Processing

Whisper, OpenAI's automatic speech recognition (ASR) system, provides robust voice command processing for VLA systems. It can convert spoken natural language into text that can be processed by language models.

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from audio_common_msgs.msg import AudioData
import speech_recognition as sr
import io
import numpy as np
from queue import Queue
import threading
import pyaudio

class WhisperVoiceProcessor(Node):
    """
    Voice processing node using Whisper for speech recognition
    """
    
    def __init__(self):
        super().__init__('whisper_voice_processor')
        
        # Publishers
        self.text_pub = self.create_publisher(String, '/voice_commands', 10)
        self.status_pub = self.create_publisher(String, '/voice_status', 10)
        
        # Initialize speech recognition
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Audio processing
        self.audio_queue = Queue()
        self.listening = False
        
        # Voice command state
        self.last_command = ""
        self.command_confidence = 0.0
        
        # Start audio listening thread
        self.audio_thread = threading.Thread(target=self.audio_worker, daemon=True)
        self.audio_thread.start()
        
        self.get_logger().info('Whisper Voice Processor initialized')

    def start_listening(self):
        """Start listening for voice commands"""
        self.listening = True
        
        # Adjust for ambient noise
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)
        
        self.get_logger().info('Listening for voice commands...')

    def stop_listening(self):
        """Stop listening for voice commands"""
        self.listening = False

    def audio_worker(self):
        """Background thread for continuous audio processing"""
        with self.microphone as source:
            while True:
                if self.listening:
                    try:
                        # Listen for audio with timeout
                        audio = self.recognizer.listen(source, timeout=1.0, phrase_time_limit=5.0)
                        
                        # Add audio to processing queue
                        self.audio_queue.put(audio)
                        
                    except sr.WaitTimeoutError:
                        # No audio detected, continue waiting
                        continue
                    except Exception as e:
                        self.get_logger().error(f'Audio recording error: {e}')
                        continue
                else:
                    # Sleep when not listening
                    import time
                    time.sleep(0.1)

    def process_audio(self):
        """Process audio from queue using Whisper (simulated)"""
        while not self.audio_queue.empty():
            audio = self.audio_queue.get()
            
            try:
                # In practice, this would use Whisper for transcription
                # For this example, we'll simulate Whisper processing
                # command_text = self.transcribe_with_whisper(audio)
                
                # Simulate transcription (in real implementation, connect to Whisper)
                command_text = self.simulate_whisper_transcription(audio)
                
                if command_text and self.validate_command(command_text):
                    # Publish processed command
                    cmd_msg = String()
                    cmd_msg.data = command_text
                    self.text_pub.publish(cmd_msg)
                    
                    self.last_command = command_text
                    self.get_logger().info(f'Recognized: {command_text}')
                    
                    # Publish status update
                    status_msg = String()
                    status_msg.data = f"Command recognized: {command_text}"
                    self.status_pub.publish(status_msg)
                
            except Exception as e:
                self.get_logger().error(f'Error processing audio: {e}')

    def simulate_whisper_transcription(self, audio):
        """
        Simulate Whisper transcription
        In practice, this would connect to Whisper API or local model
        """
        # This is a simplified simulation
        # Real implementation would use openai.Whisper or local transcription
        
        # Simulate some common robot commands
        common_commands = [
            "move forward 1 meter",
            "turn left 90 degrees", 
            "go to the kitchen",
            "pick up the red cup",
            "bring me the water bottle",
            "find my keys",
            "open the door",
            "close the window",
            "go to the living room",
            "follow me",
            "stop",
            "help"
        ]
        
        # For demonstration, return a random command
        # In practice, this would be the actual transcription result
        import random
        return random.choice(common_commands) if random.random() > 0.3 else "unrecognized command"

    def validate_command(self, command):
        """Validate that the recognized command is appropriate for the robot"""
        # Check for recognized command patterns
        valid_patterns = [
            'move', 'go', 'turn', 'pick', 'bring', 'find', 'open', 'close', 
            'stop', 'help', 'follow', 'navigate', 'grasp', 'place', 'take'
        ]
        
        command_lower = command.lower()
        return any(pattern in command_lower for pattern in valid_patterns)

    def run_voice_loop(self):
        """Main voice processing loop"""
        while rclpy.ok():
            # Process audio in queue
            self.process_audio()
            
            # Small delay to prevent CPU spinning
            import time
            time.sleep(0.01)


def main(args=None):
    rclpy.init(args=args)
    voice_processor = WhisperVoiceProcessor()
    
    # Start listening
    voice_processor.start_listening()
    
    try:
        # Run the voice processing loop in the main thread
        voice_processor.run_voice_loop()
    except KeyboardInterrupt:
        print('Whisper Voice Processor shutting down')
    finally:
        voice_processor.stop_listening()
        voice_processor.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### LLM Planning for VLA Systems

Large Language Models (LLMs) serve as the planning component of VLA systems, converting high-level natural language instructions into executable robot actions. The LLM must understand the language instruction, interpret the visual scene, and generate appropriate action sequences.

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist, PoseStamped
from action_msgs.msg import GoalStatus
from rclpy.action import ActionClient
from move_base_msgs.action import MoveBase
from geometry_msgs.msg import Pose, Point, Quaternion
import json
import re
from typing import Dict, List, Tuple

class VLALLMPlanner(Node):
    """
    LLM-based planning node for VLA systems
    Converts natural language commands into robot actions
    """
    
    def __init__(self):
        super().__init__('vla_llm_planner')
        
        # Publishers
        self.plan_pub = self.create_publisher(String, '/action_plan', 10)
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # Subscribers
        self.voice_sub = self.create_subscription(
            String, '/voice_commands', self.voice_command_callback, 10
        )
        self.scene_sub = self.create_subscription(
            String, '/scene_description', self.scene_callback, 10
        )
        self.object_sub = self.create_subscription(
            String, '/object_locations', self.object_callback, 10
        )
        
        # Action clients
        self.move_client = ActionClient(self, MoveBase, 'move_base')
        
        # Planning state
        self.scene_description = ""
        self.object_locations = {}
        self.current_task = None
        self.task_queue = []
        
        # Robot capabilities and constraints
        self.robot_capabilities = {
            'navigation': True,
            'manipulation': False,  # Assuming basic mobile robot for this example
            'max_speed': 0.5,
            'rotation_speed': 1.0
        }
        
        self.get_logger().info('VLA LLM Planner initialized')

    def voice_command_callback(self, msg):
        """Process incoming voice commands and generate action plans"""
        command = msg.data
        self.get_logger().info(f'Received command: {command}')
        
        # Generate plan based on command and current scene
        plan = self.generate_action_plan(command)
        
        if plan:
            # Publish the plan
            plan_msg = String()
            plan_msg.data = json.dumps(plan)
            self.plan_pub.publish(plan_msg)
            
            # Execute the plan
            self.execute_plan(plan)

    def scene_callback(self, msg):
        """Update with current scene description"""
        self.scene_description = msg.data
        self.get_logger().debug('Updated scene description')

    def object_callback(self, msg):
        """Update with object location information"""
        try:
            self.object_locations = json.loads(msg.data)
        except json.JSONDecodeError:
            self.get_logger().warn('Invalid object location format')

    def generate_action_plan(self, command: str) -> List[Dict]:
        """
        Generate action plan from natural language command
        This simulates LLM reasoning and planning
        """
        # In practice, this would use an LLM API call
        # For this example, we'll implement rule-based planning
        
        command = command.lower().strip()
        
        # Parse the command to understand intent and targets
        intent, targets = self.parse_command(command)
        
        if not intent:
            self.get_logger().warn(f'Could not understand command: {command}')
            return []
        
        # Generate appropriate action sequence
        plan = []
        
        if intent == 'navigate':
            # Find target location in scene description
            target_location = self.find_location_in_scene(targets)
            
            if target_location:
                plan.append({
                    'action': 'navigate',
                    'target': target_location,
                    'description': f'Navigating to {targets[0] if targets else "location"}'
                })
            else:
                self.get_logger().warn(f'Could not find location for: {targets[0] if targets else "unknown"}')
                return []
        
        elif intent == 'manipulate':
            # Find target object in scene
            target_object = self.find_object_in_scene(targets)
            
            if target_object:
                plan.extend([
                    {
                        'action': 'navigate',
                        'target': target_object['location'],
                        'description': f'Navigating to {target_object["name"]}'
                    },
                    {
                        'action': 'manipulate',
                        'target': target_object['name'],
                        'description': f'Attempting to manipulate {target_object["name"]}'
                    }
                ])
            else:
                self.get_logger().warn(f'Could not find object: {targets[0] if targets else "unknown"}')
                return []
        
        elif intent == 'simple_move':
            # Simple movement commands
            direction = targets[0] if targets else 'forward'
            distance = targets[1] if len(targets) > 1 else 1.0  # Default 1 meter
            
            plan.append({
                'action': 'simple_move',
                'direction': direction,
                'distance': float(distance),
                'description': f'Moving {direction} {distance} meters'
            })
        
        elif intent == 'rotation':
            # Rotation commands
            angle = targets[0] if targets else 90
            plan.append({
                'action': 'rotate',
                'angle': int(angle),
                'description': f'Rotating {angle} degrees'
            })
        
        else:
            self.get_logger().warn(f'Unknown intent: {intent}')
            return []
        
        return plan

    def parse_command(self, command: str) -> Tuple[str, List[str]]:
        """
        Parse natural language command to extract intent and targets
        """
        # Define command patterns
        patterns = [
            (r'(?:go to|navigate to|move to) (.+)', 'navigate'),
            (r'(?:pick up|take|grab|get) (.+)', 'manipulate'),
            (r'(?:bring|fetch|get me) (.+)', 'manipulate'),
            (r'(?:move|go) (forward|backward|left|right) ?([0-9.]+)? ?(?:meters?|m)?', 'simple_move'),
            (r'(?:turn|rotate) (left|right|around) ?([0-9.]+)?', 'rotation'),
            (r'(?:turn|rotate) ?([0-9.]+)? ?degrees?', 'rotation'),
            (r'stop', 'stop'),
            (r'help', 'help')
        ]
        
        for pattern, intent in patterns:
            match = re.search(pattern, command)
            if match:
                targets = [g for g in match.groups() if g is not None]
                return intent, targets
        
        # If no pattern matches, return None
        return None, []

    def find_location_in_scene(self, location_names: List[str]) -> str:
        """
        Find a location in the current scene description
        This is a simplified implementation
        """
        scene_lower = self.scene_description.lower()
        
        # Common location indicators
        location_keywords = {
            'kitchen': ['kitchen', 'counter', 'refrigerator', 'microwave', 'sink'],
            'living room': ['sofa', 'tv', 'couch', 'coffee table'],
            'bedroom': ['bed', 'nightstand', 'wardrobe'],
            'office': ['desk', 'computer', 'laptop', 'chair'],
            'bathroom': ['toilet', 'sink', 'mirror'],
            'hallway': ['hall', 'corridor', 'passage']
        }
        
        for loc_name in location_names:
            if loc_name in location_keywords:
                # Check if location indicators are in scene
                for keyword in location_keywords[loc_name]:
                    if keyword in scene_lower:
                        return loc_name
            
            # Also check for the literal location name
            if loc_name in scene_lower:
                return loc_name
        
        return None

    def find_object_in_scene(self, object_names: List[str]) -> Dict:
        """
        Find an object in the current scene
        """
        scene_lower = self.scene_description.lower()
        
        for obj_name in object_names:
            if obj_name in scene_lower:
                # In a real system, this would return precise location information
                return {
                    'name': obj_name,
                    'location': 'estimated_position',  # Would be actual coordinates in practice
                    'confidence': 0.8
                }
        
        return None

    def execute_plan(self, plan: List[Dict]):
        """
        Execute the generated action plan
        """
        self.get_logger().info(f'Executing plan with {len(plan)} steps')
        
        for i, action in enumerate(plan):
            self.get_logger().info(f'Step {i+1}/{len(plan)}: {action["description"]}')
            
            # Execute action based on type
            if action['action'] == 'navigate':
                self.execute_navigation(action)
            elif action['action'] == 'manipulate':
                self.execute_manipulation(action)
            elif action['action'] == 'simple_move':
                self.execute_simple_move(action)
            elif action['action'] == 'rotate':
                self.execute_rotation(action)
            elif action['action'] == 'stop':
                self.execute_stop()
            
            # Add small delay between actions
            import time
            time.sleep(0.5)
        
        self.get_logger().info('Plan execution completed')

    def execute_navigation(self, action: Dict):
        """
        Execute navigation action to a target location
        """
        # In practice, this would call navigation stack
        # For this example, we'll simulate navigation
        
        target = action['target']
        self.get_logger().info(f'Navigating to {target}')
        
        # Publish simple movement command (simulated navigation)
        cmd = Twist()
        cmd.linear.x = 0.3  # Move forward slowly
        cmd.angular.z = 0.0  # No rotation
        
        # Simulate reaching target after some time
        for _ in range(10):  # 1 second of simulated movement
            self.cmd_pub.publish(cmd)
            import time
            time.sleep(0.1)
        
        # Stop when "reached" target
        cmd.linear.x = 0.0
        cmd.angular.z = 0.0
        self.cmd_pub.publish(cmd)

    def execute_manipulation(self, action: Dict):
        """
        Execute manipulation action
        """
        # For basic mobile robot, this might just navigate closer
        target = action['target']
        self.get_logger().info(f'Approaching {target} for manipulation')
        
        # Move closer to the target
        cmd = Twist()
        cmd.linear.x = 0.2  # Approach slowly
        cmd.angular.z = 0.0
        
        for _ in range(5):  # 0.5 second approach
            self.cmd_pub.publish(cmd)
            import time
            time.sleep(0.1)
        
        # Stop
        cmd.linear.x = 0.0
        self.cmd_pub.publish(cmd)

    def execute_simple_move(self, action: Dict):
        """
        Execute simple movement command
        """
        direction = action['direction']
        distance = action['distance']
        
        # Convert direction and distance to movement
        cmd = Twist()
        
        if direction == 'forward':
            cmd.linear.x = self.robot_capabilities['max_speed']
        elif direction == 'backward':
            cmd.linear.x = -self.robot_capabilities['max_speed']
        elif direction == 'left':
            cmd.angular.z = self.robot_capabilities['rotation_speed']
        elif direction == 'right':
            cmd.angular.z = -self.robot_capabilities['rotation_speed']
        
        # Calculate time needed (simplified)
        if direction in ['forward', 'backward']:
            move_time = distance / self.robot_capabilities['max_speed']
        else:  # rotation
            move_time = abs(distance) / self.robot_capabilities['rotation_speed']
        
        # Execute movement
        self.get_logger().info(f'Moving {direction} for {move_time:.2f} seconds')
        for _ in range(int(move_time * 10)):  # 10Hz control loop
            self.cmd_pub.publish(cmd)
            import time
            time.sleep(0.1)
        
        # Stop
        cmd.linear.x = 0.0
        cmd.angular.z = 0.0
        self.cmd_pub.publish(cmd)

    def execute_rotation(self, action: Dict):
        """
        Execute rotation command
        """
        angle = action['angle']  # in degrees
        
        cmd = Twist()
        cmd.angular.z = self.robot_capabilities['rotation_speed'] if angle > 0 else -self.robot_capabilities['rotation_speed']
        
        # Calculate time for rotation (simplified)
        rotation_time = abs(angle) / (self.robot_capabilities['rotation_speed'] * 180 / 3.14159)
        
        self.get_logger().info(f'Rotating {angle} degrees')
        for _ in range(int(rotation_time * 10)):  # 10Hz control loop
            self.cmd_pub.publish(cmd)
            import time
            time.sleep(0.1)
        
        # Stop
        cmd.angular.z = 0.0
        self.cmd_pub.publish(cmd)

    def execute_stop(self):
        """
        Execute stop command
        """
        cmd = Twist()
        cmd.linear.x = 0.0
        cmd.angular.z = 0.0
        self.cmd_pub.publish(cmd)
        self.get_logger().info('Robot stopped')


def main(args=None):
    rclpy.init(args=args)
    llm_planner = VLALLMPlanner()
    
    try:
        rclpy.spin(llm_planner)
    except KeyboardInterrupt:
        print('VLA LLM Planner shutting down')
    finally:
        llm_planner.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Converting Text Commands to Robot Actions

The final component of VLA systems is the conversion of planned actions into actual robot commands. This involves mapping high-level intentions to low-level control signals.

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist, PoseStamped
from sensor_msgs.msg import LaserScan, Image
from action_msgs.msg import GoalStatus
from rclpy.action import ActionClient
from move_base_msgs.action import MoveBase
import json
import math
import numpy as np
from scipy.spatial.transform import Rotation as R

class VLAActionConverter(Node):
    """
    Converts high-level VLA plans into low-level robot actions
    """
    
    def __init__(self):
        super().__init__('vla_action_converter')
        
        # Publishers
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.goal_pub = self.create_publisher(PoseStamped, '/move_base_simple/goal', 10)
        self.status_pub = self.create_publisher(String, '/action_status', 10)
        
        # Subscribers
        self.plan_sub = self.create_subscription(
            String, '/action_plan', self.plan_callback, 10
        )
        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 10
        )
        self.odom_sub = self.create_subscription(
            String, '/robot_pose', self.pose_callback, 10  # Simplified pose representation
        )
        
        # Action converter state
        self.current_plan = None
        self.plan_index = 0
        self.robot_pose = {'x': 0.0, 'y': 0.0, 'theta': 0.0}
        self.scan_data = None
        self.is_executing = False
        
        # Robot parameters
        self.linear_vel_max = 0.5
        self.angular_vel_max = 1.0
        self.arrival_threshold = 0.2  # meters
        self.rotation_threshold = 0.1  # radians
        
        self.get_logger().info('VLA Action Converter initialized')

    def plan_callback(self, msg):
        """Receive and start executing action plan"""
        try:
            plan = json.loads(msg.data)
            self.current_plan = plan
            self.plan_index = 0
            self.is_executing = True
            
            self.get_logger().info(f'Starting execution of plan with {len(plan)} steps')
            
            # Begin plan execution
            self.execute_current_step()
            
        except json.JSONDecodeError:
            self.get_logger().error('Invalid plan format received')

    def scan_callback(self, msg):
        """Update with laser scan data for obstacle avoidance"""
        self.scan_data = {
            'ranges': np.array(msg.ranges),
            'angle_min': msg.angle_min,
            'angle_max': msg.angle_max,
            'angle_increment': msg.angle_increment
        }

    def pose_callback(self, msg):
        """Update with robot pose information"""
        try:
            pose_info = json.loads(msg.data)
            self.robot_pose.update(pose_info)
        except json.JSONDecodeError:
            # Simplified: parse basic pose string
            # In real implementation, this would use proper pose messages
            pass

    def execute_current_step(self):
        """Execute the current step in the plan"""
        if not self.current_plan or self.plan_index >= len(self.current_plan):
            self.is_executing = False
            self.publish_status("Plan execution completed")
            return
        
        current_action = self.current_plan[self.plan_index]
        
        self.get_logger().info(f'Executing step {self.plan_index + 1}: {current_action["description"]}')
        
        # Execute action based on type
        if current_action['action'] == 'navigate':
            self.execute_navigation_step(current_action)
        elif current_action['action'] == 'simple_move':
            self.execute_simple_move_step(current_action)
        elif current_action['action'] == 'rotate':
            self.execute_rotation_step(current_action)
        else:
            self.get_logger().warn(f'Unknown action type: {current_action["action"]}')
            self.plan_index += 1
            self.execute_current_step()  # Execute next step

    def execute_navigation_step(self, action):
        """Execute navigation to a specific target"""
        # For this example, we'll convert a named location to coordinates
        # In practice, this would use a map and localization system
        
        target_coords = self.get_coordinates_for_location(action['target'])
        if target_coords:
            self.navigate_to_pose(target_coords)
        else:
            self.get_logger().warn(f'Could not determine coordinates for: {action["target"]}')
            self.plan_index += 1
            self.execute_current_step()

    def execute_simple_move_step(self, action):
        """Execute a simple movement command"""
        direction = action['direction']
        distance = float(action['distance'])
        
        # Calculate target position
        current_x = self.robot_pose['x']
        current_y = self.robot_pose['y']
        current_theta = self.robot_pose['theta']
        
        if direction == 'forward':
            target_x = current_x + distance * math.cos(current_theta)
            target_y = current_y + distance * math.sin(current_theta)
        elif direction == 'backward':
            target_x = current_x - distance * math.cos(current_theta)
            target_y = current_y - distance * math.sin(current_theta)
        elif direction == 'left':  # Move left relative to current orientation
            target_x = current_x + distance * math.cos(current_theta + math.pi/2)
            target_y = current_y + distance * math.sin(current_theta + math.pi/2)
        elif direction == 'right':  # Move right relative to current orientation
            target_x = current_x + distance * math.cos(current_theta - math.pi/2)
            target_y = current_y + distance * math.sin(current_theta - math.pi/2)
        else:
            target_x, target_y = current_x, current_y
        
        # Navigate to calculated target
        target_pose = {'x': target_x, 'y': target_y, 'theta': current_theta}
        self.navigate_to_pose(target_pose)

    def execute_rotation_step(self, action):
        """Execute a rotation command"""
        angle_degrees = int(action['angle'])
        
        # Calculate target orientation
        current_theta = self.robot_pose['theta']
        target_theta = current_theta + math.radians(angle_degrees)
        
        # Normalize angle to [-π, π]
        while target_theta > math.pi:
            target_theta -= 2 * math.pi
        while target_theta < -math.pi:
            target_theta += 2 * math.pi
        
        # Perform rotation
        self.rotate_to_orientation(target_theta)

    def get_coordinates_for_location(self, location_name):
        """Convert location name to coordinates (simplified mapping)"""
        # This is a simplified location mapping
        # In practice, this would use a semantic map
        location_coords = {
            'kitchen': {'x': 3.0, 'y': 2.0, 'theta': 0.0},
            'living room': {'x': -1.0, 'y': -1.0, 'theta': 0.0},
            'bedroom': {'x': 2.0, 'y': -2.0, 'theta': 0.0},
            'office': {'x': -2.0, 'y': 1.0, 'theta': 0.0}
        }
        
        return location_coords.get(location_name.lower())

    def navigate_to_pose(self, target_pose):
        """Navigate to a specific pose using proportional control"""
        # Initialize PID-like controller
        arrived = False
        
        # Start navigation loop
        while not arrived and self.plan_index < len(self.current_plan):
            # Calculate error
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
                self.publish_status(f"Arrived at target: {target_pose}")
                
                # Move to next step
                self.plan_index += 1
                self.execute_current_step()
            else:
                # Simple proportional controller
                cmd = Twist()
                
                # Linear velocity - proportional to distance
                cmd.linear.x = min(self.linear_vel_max, max(0.1, distance_error * 0.5))
                
                # Angular velocity - proportional to angle error + correction for position
                cmd.angular.z = max(-self.angular_vel_max, 
                                   min(self.angular_vel_max, 
                                       angle_error * 1.0 + math.atan2(dy, dx) * 0.2))
                
                # Safety check for obstacles
                if self.scan_data and self.is_obstacle_ahead():
                    cmd.linear.x = 0.0
                    cmd.angular.z = 0.3  # Turn away from obstacle
                
                self.cmd_vel_pub.publish(cmd)
            
            # Small delay for control loop
            import time
            time.sleep(0.05)

    def rotate_to_orientation(self, target_theta):
        """Rotate robot to target orientation"""
        rotated = False
        
        while not rotated and self.plan_index < len(self.current_plan):
            # Calculate angle error
            angle_error = target_theta - self.robot_pose['theta']
            
            # Normalize angle error
            while angle_error > math.pi:
                angle_error -= 2 * math.pi
            while angle_error < -math.pi:
                angle_error += 2 * math.pi
            
            # Check if rotated enough
            if abs(angle_error) < self.rotation_threshold:
                rotated = True
                cmd = Twist()
                cmd.angular.z = 0.0
                self.cmd_vel_pub.publish(cmd)
                self.publish_status(f"Rotation completed to {math.degrees(target_theta):.1f}°")
                
                # Move to next step
                self.plan_index += 1
                self.execute_current_step()
            else:
                # Apply rotation
                cmd = Twist()
                cmd.angular.z = max(-self.angular_vel_max, 
                                   min(self.angular_vel_max, 
                                       angle_error * 1.0))
                
                self.cmd_vel_pub.publish(cmd)
            
            # Small delay for control loop
            import time
            time.sleep(0.05)

    def is_obstacle_ahead(self):
        """Check if there are obstacles in front of the robot"""
        if not self.scan_data:
            return False
            
        # Check front 60-degree sector for obstacles
        center_idx = len(self.scan_data['ranges']) // 2
        sector_size = len(self.scan_data['ranges']) // 12  # ~30 degrees each side
        
        front_sector = self.scan_data['ranges'][
            max(0, center_idx - sector_size//2) : 
            min(len(self.scan_data['ranges']), center_idx + sector_size//2)
        ]
        
        # Check for obstacles within 0.5 meters
        valid_ranges = [r for r in front_sector if not np.isnan(r) and r > 0]
        if valid_ranges:
            min_range = min(valid_ranges)
            return min_range < 0.5
        
        return False

    def publish_status(self, status_msg):
        """Publish action execution status"""
        msg = String()
        msg.data = status_msg
        self.status_pub.publish(msg)
        self.get_logger().info(status_msg)


def main(args=None):
    rclpy.init(args=args)
    action_converter = VLAActionConverter()
    
    try:
        rclpy.spin(action_converter)
    except KeyboardInterrupt:
        print('VLA Action Converter shutting down')
    finally:
        # Stop robot if it was moving
        cmd = Twist()
        cmd.linear.x = 0.0
        cmd.angular.z = 0.0
        action_converter.cmd_vel_pub.publish(cmd)
        
        action_converter.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Complete VLA Integration Example

Here's a complete example showing how all VLA components work together:

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import Image, LaserScan
from geometry_msgs.msg import Twist
import threading
import time

class VLAIntegratedSystem(Node):
    """
    Complete VLA system integrating vision, language, and action
    """
    
    def __init__(self):
        super().__init__('vla_integrated_system')
        
        # Publishers
        self.system_status_pub = self.create_publisher(String, '/vla_system_status', 10)
        
        # Subscribers
        self.voice_sub = self.create_subscription(
            String, '/voice_commands', self.voice_callback, 10
        )
        self.vision_sub = self.create_subscription(
            String, '/scene_description', self.vision_callback, 10
        )
        self.status_sub = self.create_subscription(
            String, '/action_status', self.action_callback, 10
        )
        
        # System state
        self.scene_knowledge = ""
        self.active_tasks = []
        self.system_active = True
        
        # Start system monitoring
        self.monitor_thread = threading.Thread(target=self.system_monitor, daemon=True)
        self.monitor_thread.start()
        
        self.get_logger().info('VLA Integrated System initialized')

    def voice_callback(self, msg):
        """Handle incoming voice commands"""
        command = msg.data
        self.get_logger().info(f'Voice command received: {command}')
        
        # Check if command requires scene understanding
        if any(word in command.lower() for word in ['there', 'find', 'get', 'go to']):
            if not self.scene_knowledge:
                self.get_logger().warn('No scene knowledge available, requesting update')
                # In practice, this would trigger a scene analysis
            else:
                self.process_complex_command(command)
        else:
            self.process_simple_command(command)

    def vision_callback(self, msg):
        """Update system with visual scene understanding"""
        self.scene_knowledge = msg.data
        self.get_logger().debug('Scene knowledge updated')

    def action_callback(self, msg):
        """Handle action execution status updates"""
        self.get_logger().info(f'Action status: {msg.data}')
        
        # Update active tasks based on status
        if 'completed' in msg.data.lower():
            if self.active_tasks:
                completed_task = self.active_tasks.pop(0)
                self.get_logger().info(f'Task completed: {completed_task}')

    def process_simple_command(self, command):
        """Process commands that don't require scene understanding"""
        simple_commands = {
            'stop': self.stop_robot,
            'help': self.provide_help,
            'status': self.report_status
        }
        
        for keyword, handler in simple_commands.items():
            if keyword in command.lower():
                handler()
                return
        
        self.get_logger().info(f'Command processed: {command} (no action required)')

    def process_complex_command(self, command):
        """Process commands requiring scene understanding and planning"""
        # In a real system, this would call the LLM planner
        # For this example, we'll simulate the planning process
        self.get_logger().info(f'Planning for complex command: {command}')
        
        # Add to active tasks
        self.active_tasks.append(command)
        
        # Publish to planning system
        plan_msg = String()
        plan_msg.data = f'{{"command": "{command}", "scene": "{self.scene_knowledge[:100]}...", "timestamp": "{time.time()}"}}'
        
        # This would go to the LLM planner (in practice, on a planning topic)
        # For this simulation, we'll just log it
        self.get_logger().info(f'Planning task sent for: {command}')

    def stop_robot(self):
        """Stop the robot immediately"""
        cmd = Twist()
        cmd.linear.x = 0.0
        cmd.angular.z = 0.0
        
        # In practice, this would publish to /cmd_vel
        self.get_logger().info('Robot stopped')

    def provide_help(self):
        """Provide help information"""
        help_text = "Available commands: go to [location], stop, help, status, pick up [object]"
        self.get_logger().info(help_text)
        
        status_msg = String()
        status_msg.data = help_text
        self.system_status_pub.publish(status_msg)

    def report_status(self):
        """Report current system status"""
        status = f"VLA System Status: {len(self.active_tasks)} tasks active, scene knowledge: {'available' if self.scene_knowledge else 'unavailable'}"
        self.get_logger().info(status)
        
        status_msg = String()
        status_msg.data = status
        self.system_status_pub.publish(status_msg)

    def system_monitor(self):
        """Monitor system health and performance"""
        while self.system_active:
            # Monitor active tasks
            if self.active_tasks:
                self.get_logger().debug(f'System has {len(self.active_tasks)} active tasks')
            
            # Check for system issues
            if not self.scene_knowledge and self.active_tasks:
                self.get_logger().warn('Active tasks but no scene knowledge - performance may be degraded')
            
            time.sleep(1.0)

    def destroy_node(self):
        """Clean up before shutdown"""
        self.system_active = False
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    vla_system = VLAIntegratedSystem()
    
    try:
        rclpy.spin(vla_system)
    except KeyboardInterrupt:
        print('VLA Integrated System shutting down')
    finally:
        vla_system.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Exercise: Implement a Complete VLA Task

Design and implement a complete VLA pipeline that can handle the following scenario:

1. A user says "Go to the kitchen and bring me the red cup"
2. The system processes the voice command using Whisper
3. The vision system identifies the kitchen area and potential red objects
4. The LLM planner generates a sequence of actions: navigate to kitchen, find red cup, approach cup, signal completion
5. The action converter executes these steps using low-level robot commands

Your implementation should include all four components discussed in this chapter: voice processing, vision processing, LLM planning, and action conversion. Demonstrate how the system handles potential failures (e.g., no red cup found) and provides appropriate feedback to the user.

### Summary

Vision-Language-Action (VLA) systems represent a significant advancement in Physical AI, enabling natural human-robot interaction through spoken commands. These systems integrate vision processing to understand the environment, language models to interpret commands and generate plans, and action systems to execute those plans. The combination of Whisper for voice recognition, LLMs for planning, and integrated action conversion creates intuitive interfaces that make robots accessible to non-technical users. As VLA technology matures, it will increasingly enable robots to perform complex tasks in human environments through natural language interaction.