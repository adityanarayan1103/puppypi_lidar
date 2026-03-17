# lidar

Minimal ROS1 lidar SLAM package for building a 2D occupancy map from `/scan`.

## What it does

- Subscribes to `/scan`
- Cleans invalid `LaserScan` samples in `scripts/scan_sanitizer.py`
- Runs `hector_mapping` as the default lightweight SLAM backend
- Optionally starts `rf2o_laser_odometry` if you want extra odometry support

## Build

```bash
cd /Users/adityanarayanverma/Desktop/puppipi/ros1_ws
catkin_make --pkg lidar
source devel/setup.bash
```

## Run

```bash
roslaunch lidar minimal_slam.launch
```

If your lidar frame is not already connected to `base_footprint`, you can publish a simple static transform:

```bash
roslaunch lidar minimal_slam.launch publish_static_laser_tf:=true laser_frame:=laser
```

If you want to add laser odometry alongside Hector:

```bash
roslaunch lidar minimal_slam.launch use_rf2o:=true
```

## Outputs

- Map topic: `/map`
- Map metadata: `/map_metadata`
- Map service: `/dynamic_map`
