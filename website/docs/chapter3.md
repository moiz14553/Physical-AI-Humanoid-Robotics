---
sidebar_position: 4
---
<!--
This chapter follows:
Physical AI & Humanoid Robotics – AI-Native Textbook Constitution v1.0.1
-->
# Chapter 3 — ROS 2 Basics

## Nodes, Topics, Services, Actions, rclpy, and Simple Robot Control

### Overview

Robot Operating System 2 (ROS 2) serves as the foundational middleware for many Physical AI systems, providing standardized tools and frameworks for robot development. Unlike traditional programming where all functionality runs in a single process, ROS 2 enables distributed computing through its communication architecture. This chapter introduces the core concepts of ROS 2, which are essential for developing modular, scalable, and maintainable robot applications.

ROS 2 builds upon the lessons learned from ROS 1 but addresses key limitations such as real-time performance, security, and support for commercial applications. Its architecture promotes best practices in robotics software engineering by encouraging decoupled components that communicate through standardized interfaces.

### Core ROS 2 Concepts

#### Nodes

In ROS 2, a node is the fundamental unit of computation. Each node performs a specific function and communicates with other nodes to achieve complex behaviors. Think of nodes as microservices in a distributed system - each focuses on a particular task while communicating through well-defined interfaces.

```
ROS 2 Node Architecture:

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   NAVIGATION    │    │      ARM        │    │   PERCEPTION    │
│     NODE        │    │    CONTROLLER   │    │      NODE       │
│                 │    │      NODE       │    │                 │
│ • Path Planning │    │ • Joint Control │    │ • Object Detect │
│ • Global Planner│    │ • Trajectory    │    │ • SLAM          │
│ • Local Planner │    │ • Kinematics    │    │ • State Estim.  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌─────────────────┐              │
         └──────────────┤    ROS 2        │──────────────┘
                        │   COMMUNICATION │
                        │                 │
                        │ • DDS Framework │
                        │ • Message Bus   │
                        │ • Discovery     │
                        └─────────────────┘
```

Nodes offer several advantages:
- **Modularity**: Each node can be developed, tested, and debugged independently
- **Reusability**: Well-designed nodes can be reused across different robot platforms
- **Fault isolation**: Problems in one node don't necessarily bring down the entire system
- **Team collaboration**: Different team members can work on different nodes simultaneously

#### Topics and Publishers/Subscribers

Topics enable asynchronous, many-to-many communication between nodes using a publish-subscribe pattern. Publishers send data to topics, and subscribers receive data from topics. This decouples nodes in time - publishers and subscribers don't need to run simultaneously.

```
Topic Communication Model:

┌─────────────────┐              ┌─────────────────┐
│  PUBLISHER      │─────────────▶│    TOPIC        │
│    NODE         │              │   /sensor_data  │
│                 │              │                 │
│ Publishes:      │              │                 │
│ • Laser scans   │              │                 │
│ • Camera images │              │                 │
│ • IMU data      │              │                 │
└─────────────────┘              └─────────────────┘
                                    ▲
                                    │
                                    │ Messages
                                    │
                                    ▼
┌─────────────────┐              ┌─────────────────┐
│  SUBSCRIBER     │              │  SUBSCRIBER     │
│    NODE 1       │              │    NODE 2       │
│ (Navigation)    │◀─────────────│ (Visualization) │
│ • Subscribes to │              │ • Subscribes to │
│ • /sensor_data  │              │ • /sensor_data  │
└─────────────────┘              └─────────────────┘
```

Common ROS 2 message types for topics include:
- `sensor_msgs/LaserScan` - LiDAR data
- `sensor_msgs/Image` - Camera images  
- `geometry_msgs/Twist` - Velocity commands
- `nav_msgs/OccupancyGrid` - Maps
- `std_msgs/String` - Text messages

#### Services

Services provide synchronous, request-response communication between nodes. When a client sends a request, it waits for the server to process the request and return a response. This pattern is ideal for infrequent actions that require immediate responses.

```
Service Communication Model:

┌─────────────────┐                    ┌─────────────────┐
│   CLIENT        │──── Request ──────▶│    SERVER       │
│   NODE          │                    │    NODE         │
│                 │                    │                 │
│ • Calls service │                    │ • Processes req │
│ • Waits for     │◀── Response ───────│ • Returns result│
│   response      │                    │                 │
└─────────────────┘                    └─────────────────┘
```

Example uses of services:
- Saving a map: `map_msgs/SaveMap`
- Setting parameters: `rcl_interfaces/SetParameters`
- Triggering calibration: Custom service types
- Emergency stop: `std_srvs/Empty`

#### Actions

Actions provide goal-oriented communication with feedback and status updates. They extend the service pattern to support long-running operations that may be preempted or provide intermediate feedback.

```
Action Communication Model:

┌─────────────────┐                                   ┌─────────────────┐
│   ACTION        │──────── Goal ────────────────────▶│   ACTION        │
│   CLIENT        │                                   │   SERVER        │
│                 │                                   │                 │
│                 │◀──── Result ──────────────────────│                 │
│                 │                                   │                 │
│                 │◀─── Feedback (continuous) ───────│                 │
│                 │                                   │                 │
│                 │◀─── Status updates ───────────────│                 │
│                 │                                   │                 │
│ • Send goal     │                                   │ • Process goal  │
│ • Cancel goal   │                                   │ • Send feedback │
│ • Get result    │                                   │ • Send status   │
└─────────────────┘                                   └─────────────────┘
```

Typical action usage:
- Navigation: `nav_msgs/MoveBaseAction`
- Arm manipulation: `control_msgs/FollowJointTrajectory`
- Object manipulation: `moveit_msgs/MoveGroupAction`

### Working with rclpy

rclpy is the Python client library for ROS 2, providing a Python interface to ROS 2's core functionality. It follows Python conventions while maintaining compatibility with the underlying C++ Real-Time Communications Layer (rcl).

#### Creating a Simple Publisher Node

Let's start with a basic publisher node that sends velocity commands:

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class VelocityPublisher(Node):
    def __init__(self):
        super().__init__('velocity_publisher')
        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        self.timer = self.create_timer(0.1, self.timer_callback)  # Publish every 0.1 seconds
        self.i = 0

    def timer_callback(self):
        msg = Twist()
        msg.linear.x = 0.5  # Move forward at 0.5 m/s
        msg.angular.z = 0.2  # Turn counterclockwise at 0.2 rad/s
        self.publisher.publish(msg)
        self.get_logger().info(f'Publishing: linear={msg.linear.x}, angular={msg.angular.z}')


def main(args=None):
    rclpy.init(args=args)
    velocity_publisher = VelocityPublisher()
    
    try:
        rclpy.spin(velocity_publisher)
    except KeyboardInterrupt:
        pass
    finally:
        velocity_publisher.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

#### Creating a Subscriber Node

Here's a complementary subscriber that processes velocity commands:

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class VelocitySubscriber(Node):
    def __init__(self):
        super().__init__('velocity_subscriber')
        self.subscription = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning

    def listener_callback(self, msg):
        self.get_logger().info(f'Received - Linear: {msg.linear.x}, Angular: {msg.angular.z}')


def main(args=None):
    rclpy.init(args=args)
    velocity_subscriber = VelocitySubscriber()
    
    try:
        rclpy.spin(velocity_subscriber)
    except KeyboardInterrupt:
        pass
    finally:
        velocity_subscriber.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

#### Service Server Implementation

Creating a service server to handle parameter changes:

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rcl_interfaces.srv import SetParameters
from rcl_interfaces.msg import Parameter, ParameterValue
from rcl_interfaces.msg import SetParametersResult

class ParameterService(Node):
    def __init__(self):
        super().__init__('parameter_service')
        self.srv = self.create_service(
            SetParameters,
            'set_robot_params',
            self.set_parameters_callback
        )
        self.parameters = {
            'max_velocity': 1.0,
            'acceleration_limit': 0.5
        }

    def set_parameters_callback(self, request, response):
        result = SetParametersResult()
        result.successful = True
        
        for param in request.parameters:
            if param.name in self.parameters:
                self.parameters[param.name] = param.value.double_value
                self.get_logger().info(f'Set {param.name} to {param.value.double_value}')
            else:
                result.successful = False
                result.reason = f'Unknown parameter: {param.name}'
                break

        response.results = [result]
        return response


def main(args=None):
    rclpy.init(args=args)
    parameter_service = ParameterService()
    
    try:
        rclpy.spin(parameter_service)
    except KeyboardInterrupt:
        pass
    finally:
        parameter_service.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Simple Robot Control Example

Let's implement a simple robot controller that combines multiple ROS 2 concepts:

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, Vector3
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Bool
import math

class SimpleRobotController(Node):
    """
    A simple robot controller demonstrating ROS 2 concepts:
    - Publishers and subscribers
    - Basic navigation logic
    - Safety control
    """
    
    def __init__(self):
        super().__init__('simple_robot_controller')
        
        # Publishers
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.emergency_stop_pub = self.create_publisher(Bool, '/emergency_stop', 10)
        
        # Subscribers
        self.scan_sub = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10
        )
        
        # Timer for control loop
        self.control_timer = self.create_timer(0.1, self.control_loop)
        
        # Robot state
        self.front_distance = float('inf')
        self.left_distance = float('inf')
        self.right_distance = float('inf')
        self.obstacle_detected = False
        self.target_angle = 0.0  # Desired heading
        self.is_moving = True
        
        self.get_logger().info('Simple Robot Controller initialized')

    def scan_callback(self, msg):
        """
        Process laser scan to detect obstacles
        """
        # Assume laser scan covers 360 degrees
        num_readings = len(msg.ranges)
        
        # Front sector (center ±30 degrees)
        front_start = num_readings // 2 - 30
        front_end = num_readings // 2 + 30
        if front_start < 0:
            front_start = 0
        if front_end >= num_readings:
            front_end = num_readings - 1
            
        front_distances = [
            d for d in msg.ranges[front_start:front_end] 
            if not math.isinf(d) and not math.isnan(d)
        ]
        self.front_distance = min(front_distances) if front_distances else float('inf')
        
        # Left sector (90 degrees left)
        left_start = num_readings // 2 + 60
        left_end = num_readings // 2 + 120
        if left_end >= num_readings:
            left_end = num_readings - 1
            
        left_distances = [
            d for d in msg.ranges[left_start:left_end]
            if not math.isinf(d) and not math.isnan(d)
        ]
        self.left_distance = min(left_distances) if left_distances else float('inf')
        
        # Right sector (90 degrees right)
        right_start = num_readings // 2 - 120
        right_end = num_readings // 2 - 60
        if right_start < 0:
            right_start = 0
            
        right_distances = [
            d for d in msg.ranges[right_start:right_end]
            if not math.isinf(d) and not math.isnan(d)
        ]
        self.right_distance = min(right_distances) if right_distances else float('inf')
        
        # Update obstacle detection
        self.obstacle_detected = self.front_distance < 0.8  # Obstacle closer than 0.8m

    def control_loop(self):
        """
        Main robot control loop
        """
        twist_cmd = Twist()
        
        if self.obstacle_detected:
            # Emergency stop if very close to obstacle
            if self.front_distance < 0.3:
                self.emergency_stop_pub.publish(Bool(data=True))
                twist_cmd.linear.x = 0.0
                twist_cmd.angular.z = 0.0
            else:
                # Wall following behavior
                twist_cmd = self.wall_follow_behavior()
        else:
            # Move forward when clear
            twist_cmd.linear.x = 0.5  # Forward speed
            twist_cmd.angular.z = 0.0  # No rotation
            
        # Publish command
        self.cmd_vel_pub.publish(twist_cmd)

    def wall_follow_behavior(self):
        """
        Simple wall following algorithm
        """
        twist = Twist()
        
        # Maintain distance from wall
        desired_distance = 0.5  # meters from wall
        tolerance = 0.1
        
        # Prefer left wall following
        if self.left_distance > desired_distance + tolerance:
            # Too far from left wall, turn left slightly
            twist.linear.x = 0.3
            twist.angular.z = 0.3
        elif self.left_distance < desired_distance - tolerance:
            # Too close to left wall, turn right slightly
            twist.linear.x = 0.3
            twist.angular.z = -0.3
        else:
            # At desired distance, go straight
            twist.linear.x = 0.4
            twist.angular.z = 0.0
            
        # Handle corner cases
        if self.front_distance < 0.6 and self.left_distance < 0.6:
            # Corner ahead, turn right
            twist.linear.x = 0.0
            twist.angular.z = -0.5
            
        return twist


def main(args=None):
    rclpy.init(args=args)
    controller = SimpleRobotController()
    
    try:
        rclpy.spin(controller)
    except KeyboardInterrupt:
        print('Robot controller interrupted')
    finally:
        controller.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Launch Files and Package Management

ROS 2 uses packages to organize code and launch files to start multiple nodes together:

Example launch file (`robot_control.launch.py`):

```python
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='my_robot_package',
            executable='velocity_publisher',
            name='vel_pub',
            parameters=[
                {'publish_rate': 10},
                {'default_linear': 0.5}
            ]
        ),
        Node(
            package='my_robot_package',
            executable='simple_robot_controller',
            name='robot_controller'
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            name='visualizer',
            arguments=['-d', 'config/my_config.rviz']
        )
    ])
```

### Best Practices for ROS 2 Development

1. **Node Design**:
   - Keep nodes focused on single responsibilities
   - Use appropriate Quality of Service (QoS) settings for different data types
   - Implement proper error handling and logging

2. **Message Design**:
   - Use standard message types when available
   - Design custom messages thoughtfully for your application
   - Consider bandwidth and latency requirements

3. **Parameter Management**:
   - Separate configuration from code using parameters
   - Use appropriate parameter types and constraints
   - Document parameter meanings and valid ranges

4. **Testing**:
   - Develop unit tests for individual nodes
   - Use simulation environments for integration testing
   - Monitor system performance and resource usage

### Exercise: Create an Obstacle Avoidance Node

Create a ROS 2 node that implements a more sophisticated obstacle avoidance algorithm. Your node should:

1. Subscribe to laser scan data
2. Publish velocity commands to navigate around obstacles
3. Implement a potential field or vector field histogram approach
4. Include safety measures to prevent collisions
5. Use parameters to configure behavior (obstacle distance thresholds, speeds)

Your solution should include both the publisher and subscriber portions, and handle edge cases like getting stuck near obstacles. Write the complete Python code and explain how it differs from the simple controller in this chapter.

### Summary

ROS 2 provides a robust framework for developing complex robot systems through its distributed architecture of nodes communicating via topics, services, and actions. Understanding these core concepts enables developers to build modular, maintainable, and scalable robot applications. The rclpy library makes these concepts accessible in Python, allowing rapid prototyping and development of Physical AI systems. As you advance in Physical AI development, mastering ROS 2 fundamentals becomes crucial for connecting perception, planning, and control systems in integrated robot applications.