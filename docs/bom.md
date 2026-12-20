# SO-ARM101 bill of materials

Quantities cover one white Follower and one black Leader. See the [printing guide](printing.md) for the printed parts and the [assembly booklet](../assembly-booklet/SO-ARM101_assembly_A5_v1.7.pdf) for installation.

## Servos

Each arm uses six STS3215 servos. Assign IDs 1–6 separately on each arm. See the [Follower diagram](../assembly-booklet/leader-follower/pages/05.png) and [Leader diagram](../assembly-booklet/leader-follower/pages/19.png) for the locations and cable paths.

| Arm | Model | Gear ratio | Servo rating | IDs | Qty |
|---|---|---|---:|---|---:|
| Follower | STS3215-C018 | 1:345 | 12 V | 1–6 | 6 |
| Leader | STS3215-C044 | 1:191 | 7.4 V | 1, 3 | 2 |
| Leader | STS3215-C001 | 1:345 | 7.4 V | 2 | 1 |
| Leader | STS3215-C046 | 1:147 | 7.4 V | 4–6 | 3 |
| **Total** | | | | | **12** |

| ID | Joint | Follower | Leader |
|:---:|---|---|---|
| 1 | Base rotation | STS3215-C018 | STS3215-C044 |
| 2 | Shoulder lift | STS3215-C018 | STS3215-C001 |
| 3 | Elbow flex | STS3215-C018 | STS3215-C044 |
| 4 | Wrist flex | STS3215-C018 | STS3215-C046 |
| 5 | Wrist roll | STS3215-C018 | STS3215-C046 |
| 6 | Gripper / trigger | STS3215-C018 | STS3215-C046 |

## Fasteners

These quantities include the hardware supplied with the servos. They cover [servo preparation](../assembly-booklet/leader-follower/pages/06.png) and all 23 [assembly steps](../steps.json).

| Fastener | Follower | Leader | Total | Supplied in |
|---|---:|---:|---:|---|
| M2×6 self-tapping screw | 28 | 29 | **57** | Servo kits |
| M3×6 screw | 6 | 6 | **12** | Servo kits |
| M3×5 screw | 44 | 40 | **84** | Fastener pack |
| M3×8 screw | 2 | 0 | **2** | Fastener pack |
| M2×8 screw | 4 | 0 | **4** | Fastener pack |
| M2.5×6 screw | 4 | 4 | **8** | Fastener pack |
| M2 nut | 4 | 0 | **4** | Fastener pack |
| M3 nut | 2 | 0 | **2** | Fastener pack |
| **Total** | **94** | **79** | **173** | |

Use one M3×6 screw per servo. On each arm, fit the disks to IDs 1–4 and 6 during preparation. Fit the remaining disk and screw to ID 5 in step 8 of the [Follower](../assembly-booklet/leader-follower/pages/14.png) and [Leader](../assembly-booklet/leader-follower/pages/27.png) instructions.

## Electronics, power and mounting

The kit pairs the **12 V supply with the Follower** and the **5 V supply with the Leader**. The 7.4 V marking in the servo table describes the Leader servo model. See the [power and tools page](../assembly-booklet/leader-follower/pages/02.png).

| Item | Qty | Kit box |
|---|---:|:---:|
| 3-inch table clamp | 4 | 3 |
| OV2735 camera kit | 1 | 4 |
| Bus servo adapter | 2 | 4 |
| Black servo cable | 12 | 4 |
| 5 V, 4 A desktop power supply (C8) | 1 | 6 |
| 12 V, 5 A desktop power supply (C8) | 1 | 6 |
| IEC C7 power cord, 1 m | 2 | 6 |
| USB-C cable | 2 | 6 |
| USB adapter | 2 | 6 |

For packing quantities and box layouts, see the [kitting guide v0.7](../kitting/SO-ARM101_KITTING_BOXES_v0.7.pdf).
