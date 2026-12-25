# Icons Index (Auto-Generated)

Total: **99 icons** across **12 categories** (loaded by `\input{icons}`).
Every `pic` defines `(-box)` and `(-label)`, and supports `label=`, `scale=` (plus `color=` on `pid block`, `encoder`, `dc motor`, `resistor`, `switch l2`).
Read this index first for lookup instead of loading `icons.tex` or `icons/*.tex`.

## 1. Control Block Diagram Elements (`icons/control.tex`, 6)

| `pic` Name | Named Anchors |
|---|---|
| `sum junction` | `-in`, `-out`, `-north`, `-south` |
| `pid block` | `-in`, `-out` |
| `plant block` | `-in`, `-out` |
| `saturation` | `-in`, `-out` |
| `adc dac` | `-in`, `-out` |
| `gain` | `-in`, `-out` |

## 2. Sensors and Feedback (`icons/sensors.tex`, 5)

| `pic` Name | Named Anchors |
|---|---|
| `encoder` | `-in`, `-out`, `-mount` |
| `imu sensor` | `-in`, `-out`, `-mount` |
| `load cell` | `-in`, `-out`, `-mount` |
| `proximity sensor` | `-in`, `-out`, `-mount` |
| `ultrasonic` | `-in`, `-out`, `-mount` |

## 3. Motors and Actuators (`icons/motors.tex`, 4)

| `pic` Name | Named Anchors |
|---|---|
| `dc motor` | `-shaft` |
| `servo actuator` | `-box` |
| `hydraulic cylinder` | `-box` |
| `inverter drive` | `-box` |

## 4. Mechanical Systems and Power Transmission (`icons/mechanical.tex`, 6)

| `pic` Name | Named Anchors |
|---|---|
| `mass block` | `-box` |
| `spring` | `-box` |
| `damper` | `-box` |
| `gear pair` | `-box` |
| `gear` | `-box` |
| `fixed wall` | `-box` |

## 5. Electronics and Microcontrollers (`icons/electronics.tex`, 18)

| `pic` Name | Named Anchors |
|---|---|
| `opamp` | `-inp`, `-inn`, `-out` |
| `resistor` | `-p1`, `-p2` |
| `capacitor` | `-p1`, `-p2` |
| `mosfet` | `-g`, `-d`, `-s` |
| `mcu` | `-box` |
| `bjt npn` | `-b`, `-c`, `-e` |
| `bjt pnp` | `-b`, `-e`, `-c` |
| `potentiometer` | `-p1`, `-p2`, `-wiper` |
| `dep current source` | `-p1`, `-p2` |
| `dep voltage source` | `-p1`, `-p2` |
| `ac voltage source` | `-p1`, `-p2` |
| `dc current source` | `-p1`, `-p2` |
| `gnd symbol` | `-in` |
| `vcc rail` | `-in` |
| `vee rail` | `-in` |
| `speaker` | `-p1`, `-p2` |
| `microphone` | `-p1`, `-p2` |
| `amp stage` | `-in`, `-out` |

## 6. Power, Protection and Switching (`icons/power.tex`, 9)

| `pic` Name | Named Anchors |
|---|---|
| `flyback diode` | `-a`, `-k` |
| `inductor` | `-p1`, `-p2` |
| `power supply` | `-vout`, `-gnd` |
| `relay` | `-c1`, `-c2`, `-nc`, `-no`, `-com` |
| `zener diode` | `-a`, `-k` |
| `triac` | `-a2`, `-a1`, `-g` |
| `igbt` | `-g`, `-c`, `-e` |
| `transformer` | `-p1`, `-p2`, `-s1`, `-s2` |
| `optoisolator` | `-a`, `-k`, `-c`, `-e` |

## 7. Robotics (`icons/robotics.tex`, 8)

| `pic` Name | Named Anchors |
|---|---|
| `coord frame` | `-box` |
| `revolute joint` | `-in`, `-out` |
| `robotic arm` | `-base`, `-ee` |
| `parallel gripper` | `-mount`, `-tip` |
| `mobile robot` | `-box` |
| `lidar sensor` | `-box` |
| `coord frame 3d` | `-origin` |
| `revolute joint 3d` | `-top`, `-bottom` |

## 8. Network, Security and Systems (`icons/network.tex`, 4)

| `pic` Name | Named Anchors |
|---|---|
| `router` | `-box` |
| `switch l2` | `-box` |
| `firewall` | `-box` |
| `server` | `-box` |

## 9. ROS 2 Ecosystem and Middleware (`icons/ros2.tex`, 5)

| `pic` Name | Named Anchors |
|---|---|
| `ros2 node` | `-box` |
| `ros2 topic` | `-box` |
| `ros2 service` | `-box` |
| `tf2 transform` | `-box` |
| `urdf model` | `-box` |

## 10. Gear Types - 2D & 3D Views (`icons/gears.tex`, 15)

| `pic` Name | Named Anchors |
|---|---|
| `spur gear side` | `-shaftL`, `-shaftR`, `-meshTop`, `-meshBot` |
| `helical gear rh` | `-shaftL`, `-shaftR`, `-meshTop`, `-meshBot` |
| `helical gear lh` | `-shaftL`, `-shaftR`, `-meshTop`, `-meshBot` |
| `bevel gear side` | `-shaft`, `-apex`, `-meshTop`, `-meshBot` |
| `worm screw` | `-shaftL`, `-shaftR`, `-mesh` |
| `herringbone gear` | `-shaftL`, `-shaftR`, `-meshTop`, `-meshBot` |
| `rack and pinion` | `-shaft`, `-left`, `-right`, `-mesh` |
| `internal gear` | `-ringCenter`, `-pinionCenter`, `-left`, `-right`, `-mesh` |
| `worm and wheel` | `-shaftL`, `-shaftR`, `-wheelCenter`, `-mesh` |
| `spur gear 3d` | `-shaftL`, `-shaftR`, `-meshTop`, `-meshBot` |
| `bevel gear 3d` | `-shaft`, `-apex`, `-meshTop`, `-meshBot` |
| `internal ring gear` | `-ringCenter`, `-pinionCenter`, `-left`, `-right`, `-mesh` |
| `planetary gearset` | `-sun`, `-carrier`, `-ring` |
| `planetary gearset 3d` | `-sun`, `-carrier`, `-ring` |
| `gearbox assembly` | `-in`, `-out` |

## 11. Rolling-element Bearings (`icons/bearings.tex`, 13)

| `pic` Name | Named Anchors |
|---|---|
| `ball bearing` | `-left`, `-right`, `-top`, `-bottom` |
| `angular contact bearing` | `-left`, `-right`, `-top`, `-bottom` |
| `cylindrical roller bearing` | `-left`, `-right`, `-top`, `-bottom` |
| `tapered roller bearing` | `-left`, `-right`, `-top`, `-bottom` |
| `thrust ball bearing` | `-left`, `-right`, `-top`, `-bottom` |
| `bearing symbol` | `-left`, `-right`, `-top`, `-bottom` |
| `self aligning ball bearing` | `-left`, `-right`, `-top`, `-bottom` |
| `double row ball bearing` | `-left`, `-right`, `-top`, `-bottom` |
| `ball bearing 3d` | `-left`, `-right`, `-top`, `-bottom` |
| `spherical roller bearing` | `-left`, `-right`, `-top`, `-bottom` |
| `needle roller bearing` | `-left`, `-right`, `-top`, `-bottom` |
| `thrust roller bearing` | `-left`, `-right`, `-top`, `-bottom` |
| `roller bearing 3d` | `-left`, `-right`, `-top`, `-bottom` |

## 12. Shaft & Key Elements (`icons/shafts_keys.tex`, 6)

| `pic` Name | Named Anchors |
|---|---|
| `stepped shaft` | `-left`, `-right`, `-seatL`, `-seatM`, `-seatR` |
| `parallel key` | `-in`, `-out` |
| `woodruff key` | `-in`, `-out` |
| `splined shaft` | `-left`, `-right` |
| `retaining ring` | `-left`, `-right` |
| `oil seal` | `-left`, `-right` |
