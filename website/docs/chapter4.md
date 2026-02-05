---
sidebar_position: 5
---
<!--
This chapter follows:
Physical AI & Humanoid Robotics – AI-Native Textbook Constitution v1.0.1
-->

# Chapter 4 — Simulation: Gazebo & Unity

## Physics Simulation, URDF/SDF, Sensors, and Unity Visual Interaction

### Overview

Simulation plays a crucial role in Physical AI development, providing safe, cost-effective, and repeatable environments for testing and training robot systems. Two primary simulation platforms dominate the field: Gazebo (the traditional ROS-focused simulator) and Unity (the newer option for photorealistic and game-quality simulations). This chapter explores both approaches, their strengths, and how to leverage them for effective Physical AI development.

Simulation offers several key advantages for Physical AI:
- **Safe testing**: Test dangerous maneuvers without risk to hardware or humans
- **Cost reduction**: Eliminate hardware procurement and maintenance costs
- **Repeatability**: Reproduce specific scenarios consistently for debugging
- **Accelerated learning**: Speed up training by running multiple scenarios in parallel
- **Scenario creation**: Generate diverse training environments and situations

### Gazebo: The Traditional Robotics Simulator

Gazebo is the most widely adopted robotics simulator in the ROS ecosystem. Built on the Open Dynamics Engine (ODE) and later upgraded to support multiple physics engines, Gazebo provides realistic physics simulation with integrated sensor modeling.

#### Gazebo Architecture and Components

```
Gazebo Architecture:

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   GAZEBO GUI    │    │  GAZEBO SERVER  │    │   PHYSICS       │
│   (Visualizer)  │    │   (Simulation)  │    │   ENGINE        │
│                 │    │                 │    │                 │
│ • 3D Rendering  │    │ • Physics       │    │ • ODE/Bullet/   │
│ • Scene Editor  │    │ • Collision     │    │   Dart/etc.     │
│ • Camera Views  │    │ • Joint Control │    │ • Constraints   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 ▼
                    ┌─────────────────────────┐
                    │      SENSORS            │
                    │                         │
                    │ • Cameras               │
                    │ • LiDAR                 │
                    │ • IMU                   │
                    │ • Force sensors         │
                    └─────────────────────────┘
```

#### URDF: Unified Robot Description Format

URDF (Unified Robot Description Format) is an XML-based format used to describe robot structure, joints, and kinematic properties. It serves as the bridge between real robots and their simulation counterparts.

Basic URDF structure example:

```xml
<?xml version="1.0"?>
<robot name="simple_robot">
  <!-- Base link -->
  <link name="base_link">
    <visual>
      <origin xyz="0 0 0.1" rpy="0 0 0"/>
      <geometry>
        <box size="0.5 0.5 0.2"/>
      </geometry>
      <material name="blue">
        <color rgba="0 0 1 1"/>
      </material>
    </visual>
    
    <collision>
      <origin xyz="0 0 0.1" rpy="0 0 0"/>
      <geometry>
        <box size="0.5 0.5 0.2"/>
      </geometry>
    </collision>
    
    <inertial>
      <mass value="1.0"/>
      <inertia ixx="0.1" ixy="0.0" ixz="0.0" 
               iyy="0.1" iyz="0.0" izz="0.1"/>
    </inertial>
  </link>
  
  <!-- Wheel links -->
  <link name="wheel_front_left">
    <visual>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.1" length="0.05"/>
      </geometry>
    </visual>
    <collision>
      <geometry>
        <cylinder radius="0.1" length="0.05"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="0.2"/>
      <inertia ixx="0.001" ixy="0.0" ixz="0.0" 
               iyy="0.001" iyz="0.0" izz="0.001"/>
    </inertial>
  </link>
  
  <!-- Joints connecting links -->
  <joint name="front_left_wheel_hinge" type="continuous">
    <parent link="base_link"/>
    <child link="wheel_front_left"/>
    <origin xyz="0.15 -0.2 0" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
  </joint>
  
  <!-- Additional joints for other wheels -->
  <link name="wheel_front_right">
    <visual>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.1" length="0.05"/>
      </geometry>
    </visual>
    <collision>
      <geometry>
        <cylinder radius="0.1" length="0.05"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="0.2"/>
      <inertia ixx="0.001" ixy="0.0" ixz="0.0" 
               iyy="0.001" iyz="0.0" izz="0.001"/>
    </inertial>
  </link>
  
  <joint name="front_right_wheel_hinge" type="continuous">
    <parent link="base_link"/>
    <child link="wheel_front_right"/>
    <origin xyz="0.15 0.2 0" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
  </joint>
</robot>
```

#### SDF: Simulation Description Format

SDF (Simulation Description Format) is Gazebo's native format, more flexible than URDF and supporting entire simulation worlds. SDF files describe complete environments including robots, obstacles, lights, and terrain.

Sample SDF world file:

```xml
<?xml version="1.0" ?>
<sdf version="1.7">
  <world name="simple_world">
    <!-- Physics engine configuration -->
    <physics type="ode">
      <gravity>0 0 -9.8</gravity>
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1.0</real_time_factor>
      <real_time_update_rate>1000.0</real_time_update_rate>
    </physics>
    
    <!-- Ground plane -->
    <include>
      <uri>model://ground_plane</uri>
    </include>
    
    <!-- Sunlight -->
    <include>
      <uri>model://sun</uri>
    </include>
    
    <!-- Models can be included from model database or specified inline -->
    <model name="simple_robot">
      <!-- Robot definition would go here -->
      <pose>0 0 0.1 0 0 0</pose>
      <!-- ... (similar to URDF but in SDF format) -->
    </model>
    
    <!-- Static obstacles -->
    <model name="table">
      <static>true</static>
      <pose>2 0 0.5 0 0 0</pose>
      <link name="table_base">
        <collision name="collision">
          <geometry>
            <box>
              <size>1.0 0.5 1.0</size>
            </box>
          </geometry>
        </collision>
        <visual name="visual">
          <geometry>
            <box>
              <size>1.0 0.5 1.0</size>
            </box>
          </geometry>
          <material>
            <ambient>0.8 0.4 0.2 1</ambient>
            <diffuse>0.8 0.4 0.2 1</diffuse>
          </material>
        </visual>
      </link>
    </model>
  </world>
</sdf>
```

#### Integrating Sensors in Gazebo

Gazebo supports various simulated sensors that closely mimic their real-world counterparts:

```xml
<!-- Example of a camera sensor in URDF/SDF -->
<gazebo reference="camera_link">
  <sensor type="camera" name="camera1">
    <update_rate>30.0</update_rate>
    <camera name="head">
      <horizontal_fov>1.3962634</horizontal_fov>
      <image>
        <width>800</width>
        <height>600</height>
        <format>R8G8B8</format>
      </image>
      <clip>
        <near>0.1</near>
        <far>100</far>
      </clip>
    </camera>
    <plugin name="camera_controller" filename="libgazebo_ros_camera.so">
      <alwaysOn>true</alwaysOn>
      <updateRate>0.0</updateRate>
      <cameraName>simple_camera</cameraName>
      <imageTopicName>image_raw</imageTopicName>
      <cameraInfoTopicName>camera_info</cameraInfoTopicName>
      <frameName>camera_optical_frame</frameName>
      <hackBaseline>0.07</hackBaseline>
      <distortion_k1>0.0</distortion_k1>
      <distortion_k2>0.0</distortion_k2>
      <distortion_k3>0.0</distortion_k3>
      <distortion_t1>0.0</distortion_t1>
      <distortion_t2>0.0</distortion_t2>
    </plugin>
  </sensor>
</gazebo>

<!-- Example of a LiDAR sensor in URDF/SDF -->
<gazebo reference="lidar_link">
  <sensor type="ray" name="hokuyo_sensor">
    <pose>0 0 0 0 0 0</pose>
    <visualize>true</visualize>
    <update_rate>40</update_rate>
    <ray>
      <scan>
        <horizontal>
          <samples>720</samples>
          <resolution>1</resolution>
          <min_angle>-1.570796</min_angle>
          <max_angle>1.570796</max_angle>
        </horizontal>
      </scan>
      <range>
        <min>0.10</min>
        <max>30.0</max>
        <resolution>0.01</resolution>
      </range>
    </ray>
    <plugin name="gazebo_ros_laser" filename="libgazebo_ros_ray_sensor.so">
      <ros>
        <namespace>/laser_scanner</namespace>
        <remapping>~/out:=scan</remapping>
      </ros>
      <output_type>sensor_msgs/LaserScan</output_type>
    </plugin>
  </sensor>
</gazebo>
```

### Unity: Photorealistic Simulation for Physical AI

Unity represents a newer approach to robotics simulation, leveraging game engine technology for photorealistic environments and advanced graphics capabilities. Unity simulation is particularly valuable for training computer vision systems and testing perception algorithms.

#### Unity for Robotics Architecture

```
Unity Robotics Architecture:

┌─────────────────┐    ┌─────────────────┐    └─────────────────┐
│ VISUALIZATION   │    │   PHYSICS       │    │   NETWORKING    │
│   SYSTEM        │    │   ENGINE        │    │   SYSTEM        │
│                 │    │                 │    │                 │
│ • High-fidelity │    │ • PhysX         │    │ • ROS TCP/IP    │
│ • Realistic     │    │ • Collision     │    │ • REST APIs     │
│   lighting      │    │ • Joint control │    │ • WebSocket     │
│ • Materials     │    │ • Dynamics      │    │ • MQTT          │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 ▼
                    ┌─────────────────────────┐
                    │    UNITY ROBOTICS       │
                    │    BRIDGE/HUB           │
                    │                         │
                    │ • Sensor simulation     │
                    │ • ROS message conversion│
                    │ • Control interface     │
                    └─────────────────────────┘
```

#### Unity Robotics Simulation Benefits

Unity offers several advantages for specific Physical AI applications:

**Photorealistic Graphics:**
- Advanced rendering with realistic materials and lighting
- Support for physically-based rendering (PBR)
- Day/night cycle simulation
- Weather effects and atmospheric conditions

**Advanced Physics:**
- PhysX engine for realistic collision dynamics
- Soft body physics for deformable objects
- Fluid dynamics simulation
- Granular physics for complex materials

**Asset Creation:**
- Extensive asset store for environments and objects
- Easy environment authoring tools
- Animation and rigging capabilities
- Particle effects and advanced visual systems

### Implementing Simulation with ROS 2

#### Gazebo with ROS 2 Integration

Integration between Gazebo and ROS 2 is facilitated through the `gazebo_ros_pkgs` package and ROS 2 control interfaces:

Python example for controlling a simulated robot:

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import String
from sensor_msgs.msg import LaserScan, Image
import math
import numpy as np

class SimulationController(Node):
    """
    Controller for simulated robot in Gazebo
    Demonstrates integration between ROS 2 and Gazebo simulation
    """
    
    def __init__(self):
        super().__init__('simulation_controller')
        
        # Publishers
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.status_pub = self.create_publisher(String, '/sim_status', 10)
        
        # Subscribers
        self.scan_sub = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10
        )
        
        self.image_sub = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            10
        )
        
        # Timer for control loop
        self.control_timer = self.create_timer(0.1, self.control_loop)
        
        # Robot state
        self.scan_data = None
        self.last_image = None
        self.sequence_number = 0
        self.robot_state = "idle"  # idle, navigating, avoiding, etc.
        
        self.get_logger().info('Simulation Controller initialized')

    def scan_callback(self, msg):
        """Process laser scan data from simulated sensors"""
        self.scan_data = {
            'ranges': msg.ranges,
            'intensities': msg.intensities,
            'angle_min': msg.angle_min,
            'angle_max': msg.angle_max,
            'angle_increment': msg.angle_increment
        }

    def image_callback(self, msg):
        """Process camera images from simulated camera"""
        # Store image metadata - actual image processing would happen here
        self.last_image = {
            'height': msg.height,
            'width': msg.width,
            'encoding': msg.encoding,
            'step': msg.step
        }

    def control_loop(self):
        """Main simulation control loop"""
        # Publish robot status
        status_msg = String()
        status_msg.data = f"Sequence: {self.sequence_number}, State: {self.robot_state}"
        self.status_pub.publish(status_msg)
        
        # Robot control logic
        cmd_vel = Twist()
        
        if self.scan_data is not None:
            # Simple navigation with obstacle avoidance
            if self.is_obstacle_ahead():
                self.robot_state = "avoiding"
                cmd_vel = self.avoid_obstacles()
            else:
                self.robot_state = "navigating"
                cmd_vel = self.navigate_forward()
        else:
            # If no sensor data available, stop the robot
            self.robot_state = "waiting_for_sensors"
            cmd_vel.linear.x = 0.0
            cmd_vel.angular.z = 0.0
            
        # Publish velocity command
        self.cmd_vel_pub.publish(cmd_vel)
        self.sequence_number += 1
        
        self.get_logger().debug(f'Published command: linear={cmd_vel.linear.x}, angular={cmd_vel.angular.z}')

    def is_obstacle_ahead(self):
        """Check if there are obstacles in the front sector of the laser scan"""
        if self.scan_data is None:
            return False
            
        # Get front 60-degree sector (30 degrees left and right of center)
        center_idx = len(self.scan_data['ranges']) // 2
        sector_size = len(self.scan_data['ranges']) // 12  # Approximately 30 degrees
        
        front_sector = self.scan_data['ranges'][
            max(0, center_idx - sector_size//2) : 
            min(len(self.scan_data['ranges']), center_idx + sector_size//2)
        ]
        
        # Filter out invalid ranges and check for obstacles closer than 1 meter
        valid_distances = [d for d in front_sector if not math.isinf(d) and not math.isnan(d)]
        
        if not valid_distances:
            return False  # No valid readings
            
        min_distance = min(valid_distances)
        return min_distance < 1.0  # Obstacle within 1 meter

    def navigate_forward(self):
        """Return velocity command to move forward"""
        cmd = Twist()
        cmd.linear.x = 0.5  # Forward velocity
        cmd.angular.z = 0.0  # No turning
        return cmd

    def avoid_obstacles(self):
        """Return velocity command to avoid obstacles"""
        # Enhanced obstacle avoidance
        if self.scan_data is None:
            return Twist()  # Stop if no data
            
        center_idx = len(self.scan_data['ranges']) // 2
        total_sectors = 5  # Divide scan into 5 sectors
        sector_size = len(self.scan_data['ranges']) // total_sectors
        
        # Calculate average distance in each sector
        sectors = []
        for i in range(total_sectors):
            start_idx = i * sector_size
            end_idx = start_idx + sector_size if i < total_sectors - 1 else len(self.scan_data['ranges'])
            
            sector_ranges = self.scan_data['ranges'][start_idx:end_idx]
            valid_ranges = [r for r in sector_ranges if not math.isinf(r) and not math.isnan(r)]
            avg_distance = sum(valid_ranges) / len(valid_ranges) if valid_ranges else 0
            
            sectors.append(avg_distance)
        
        # Choose direction based on available space
        cmd = Twist()
        if sectors[0] > 0.5:  # Far left has space
            cmd.linear.x = 0.2
            cmd.angular.z = 0.5  # Turn left
        elif sectors[4] > 0.5:  # Far right has space
            cmd.linear.x = 0.2
            cmd.angular.z = -0.5  # Turn right
        elif sectors[1] > 0.5:  # Left has space
            cmd.linear.x = 0.1
            cmd.angular.z = 0.3  # Turn slightly left
        elif sectors[3] > 0.5:  # Right has space
            cmd.linear.x = 0.1
            cmd.angular.z = -0.3  # Turn slightly right
        else:  # No clear path, rotate in place
            cmd.linear.x = 0.0
            cmd.angular.z = 0.5  # Rotate left
            
        return cmd


def main(args=None):
    rclpy.init(args=args)
    sim_controller = SimulationController()
    
    try:
        rclpy.spin(sim_controller)
    except KeyboardInterrupt:
        print('Simulation controller shutting down')
    finally:
        sim_controller.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

#### Unity with ROS 2 Integration Example

For Unity integration, here's an example of how to connect Unity to ROS 2 using the Unity Robotics Hub:

C# script for Unity integration:

```csharp
using UnityEngine;
using RosSharp.RosBridgeClient;
using RosSharp.Messages.Geometry;

public class UnityRobotController : MonoBehaviour
{
    [Header("ROS Connection")]
    public RosSocket rosSocket;
    public string cmdVelTopic = "/cmd_vel";
    
    [Header("Robot Configuration")]
    public float linearSpeed = 1.0f;
    public float angularSpeed = 1.0f;
    public Transform robotBody;
    
    private float linearVelocity = 0.0f;
    private float angularVelocity = 0.0f;
    
    void Start()
    {
        // Initialize ROS connection
        if (rosSocket != null)
        {
            rosSocket.Subscribe<Twist>(
                cmdVelTopic, 
                ReceiveTwistCommand
            );
        }
    }
    
    void FixedUpdate()
    {
        // Apply movement to robot body
        if (robotBody != null)
        {
            // Apply linear movement
            robotBody.Translate(Vector3.forward * linearVelocity * linearSpeed * Time.fixedDeltaTime);
            
            // Apply angular movement
            robotBody.Rotate(Vector3.up, angularVelocity * angularSpeed * Time.fixedDeltaTime);
        }
        
        // Update robot state (for simulation)
        UpdateRobotPhysics();
    }
    
    void ReceiveTwistCommand(Twist msg)
    {
        // Convert ROS Twist message to Unity movement
        linearVelocity = (float)msg.linear.x;
        angularVelocity = (float)msg.angular.z;
    }
    
    void UpdateRobotPhysics()
    {
        // Apply physics constraints and collision detection
        // This could include ground contact, friction, etc.
        
        // Example: Ensure robot stays on ground
        RaycastHit hit;
        if (Physics.Raycast(transform.position, Vector3.down, out hit, 10.0f))
        {
            float groundDistance = hit.distance;
            if (groundDistance > 0.1f && groundDistance < 0.5f)
            {
                // Adjust height to stay at ground level
                transform.position = new Vector3(
                    transform.position.x,
                    hit.point.y + 0.2f,  // Offset from ground
                    transform.position.z
                );
            }
        }
    }
    
    void OnDestroy()
    {
        // Clean up ROS connection
        if (rosSocket != null)
        {
            rosSocket.Close();
        }
    }
}

// Example sensor publisher script (Camera)
using UnityEngine;
using RosSharp.RosBridgeClient;
using RosSharp.Messages.Sensor;

public class UnityCameraPublisher : MonoBehaviour
{
    [Header("Camera Configuration")]
    public Camera cameraComponent;
    public string imageTopic = "/unity_camera/image_raw";
    public int width = 640;
    int height = 480;
    
    private RenderTexture renderTexture;
    private Texture2D texture2D;
    
    void Start()
    {
        // Create render texture for camera
        renderTexture = new RenderTexture(width, height, 24);
        cameraComponent.targetTexture = renderTexture;
        
        texture2D = new Texture2D(width, height, TextureFormat.RGB24, false);
    }
    
    void Update()
    {
        // Capture camera image and publish to ROS
        if (rosSocket != null)
        {
            // Copy render texture to readable texture
            RenderTexture.active = renderTexture;
            texture2D.ReadPixels(new Rect(0, 0, width, height), 0, 0);
            texture2D.Apply();
            
            // Convert to ROS image format and publish
            // (Actual implementation would depend on specific ROS bridge)
        }
    }
}
```

### Simulation Best Practices

#### Model Accuracy

Accuracy in simulation directly affects transferability to real robots:

1. **Physical Properties**: Match mass, inertia, and friction coefficients to real hardware
2. **Geometry**: Accurately model dimensions and collision shapes
3. **Actuator Dynamics**: Simulate motor delays, joint limits, and power constraints
4. **Sensor Noise**: Add realistic noise models to sensor outputs
5. **Environmental Conditions**: Accurately model lighting, textures, and physics parameters

#### Domain Randomization

For robust perception systems, use domain randomization to train models that generalize:

- Vary lighting conditions, shadows, and reflections
- Change surface textures and materials
- Introduce different environmental contexts
- Add sensor noise variations
- Simulate different camera characteristics

#### Transfer Learning Techniques

Maximize the value of simulation through effective transfer strategies:

1. **Sim-to-Real Gap Reduction**: Carefully calibrate simulators to match real-world behavior
2. **Curriculum Learning**: Start with simple tasks and gradually increase complexity
3. **Meta-Learning**: Train models to quickly adapt to new environments
4. **Data Augmentation**: Enhance simulated data with realistic transformations

### Exercise: Creating a Custom Simulation Environment

Design and implement a complete simulation setup for a mobile manipulator robot. Your solution should include:

1. A URDF model for a wheeled mobile platform with a robotic arm
2. A Gazebo world file with interesting obstacles and objects
3. At least three different sensor types (e.g., camera, LiDAR, IMU)
4. A ROS 2 node that controls the robot to navigate to waypoints while avoiding obstacles
5. A simple manipulation task where the robot picks up and moves objects

Create the necessary files and provide a launch file to start the entire simulation. Explain how your simulation could be enhanced with Unity for more realistic perception training.

### Summary

Simulation is indispensable for Physical AI development, offering safe, cost-effective, and repeatable environments for training and testing robot systems. Gazebo provides accurate physics simulation and deep ROS integration, while Unity offers photorealistic environments for advanced perception training. Understanding both approaches and their respective strengths enables developers to choose the right simulation tools for specific Physical AI tasks, from basic navigation to complex manipulation scenarios.