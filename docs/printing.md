# Printing the SO-ARM101 parts

For one Black & White kit, print **13 parts per arm**. Each arm project contains 12 parts. Print the two Robonine logos separately. The practice objects are listed [below](#practice-objects).

## Print projects and CAD files

Open the 3MF files as projects in **Bambu Studio** to retain the plate layout and print settings. The STEP files contain the complete mechanical assemblies, including the servos and fasteners.

| Arm | Main project | Logo project | STEP assembly |
|---|---|---|---|
| White Follower | [Follower 3MF](../printing_parts/3mf/SO-ARM101_Follower_Robo9.3mf) | [White base, black logo](../printing_parts/3mf/logo_white_base.3mf) | [SO101 Follower.STEP](../step/SO101%20Follower.STEP) |
| Black Leader | [Leader 3MF](../printing_parts/3mf/SO-ARM101_Leader_Robo9.3mf) | [Black base, white logo](../printing_parts/3mf/logo_black_base.3mf) | [SO101 Leader.STEP](../step/SO101%20Leader.STEP) |

## Parts checklist

Use [PDF page 3 of the v1.7 booklet](../assembly-booklet/SO-ARM101_assembly_A5_v1.7.pdf#page=3) to identify the shapes. The [bill of materials](bom.md) lists the servos, electronics and fasteners shown below the printed parts.

![SO-ARM101 inventory page showing all printed arm parts and hardware](../assembly-booklet/leader-follower/pages/03.png)

The names match [kitting boxes 1 and 2](../kitting/SO-ARM101_KITTING_BOXES_v0.7.pdf). Several shared parts retain the SO102 suffix in the SO-ARM101 kit.

| Part | Follower | Leader | Total | Box |
|---|---:|---:|---:|:---:|
| `Base_SO102` | 1 | 1 | 2 | 2 |
| `Base_motor_holder_SO102` | 1 | 1 | 2 | 1 |
| `Motor_holder_SO101_Base` | 1 | 1 | 2 | 1 |
| `Rotation_Pitch_SO102` | 1 | 1 | 2 | 2 |
| `Upper_arm_SO101` | 1 | 1 | 2 | 1 |
| `Under_arm_SO101` | 1 | 1 | 2 | 1 |
| `Motor_holder_SO101_Wrist` | 1 | 1 | 2 | 1 |
| `Wrist_Roll_Pitch_SO101` | 1 | 1 | 2 | 2 |
| `Wrist_Roll_Follower_SO101` | 1 | 0 | 1 | 2 |
| `Moving_Jaw_SO101` | 1 | 0 | 1 | 2 |
| `SO-ARM101_camera_wrist_mount` | 1 | 0 | 1 | 2 |
| `Wrist_Roll_SO101` | 0 | 1 | 1 | 1 |
| `Handle_SO101` | 0 | 1 | 1 | 2 |
| `Trigger_SO101` | 0 | 1 | 1 | 2 |
| `WaveShare_Mounting_Plate_SO102` | 1 | 1 | 2 | 1 |
| `Logo` (`r9_logo` in the booklet) | 1 | 1 | 2 | 2 |
| **Total** | **13** | **13** | **26** | |

## Saved print settings

All six projects use a 0.4 mm nozzle and 0.20 mm layers. These are the saved project defaults. Select your actual printer and filament, then check the sliced preview for supports and color assignments.

| Project | Printer | Filament profile | Walls | Top / bottom layers | Infill |
|---|---|---|---:|:---:|---|
| Follower | Bambu Lab A1 | Generic PLA | 4 | 4 / 4 | 30% cubic |
| Leader | Bambu Lab A1 | Generic PLA | 3 | 5 / 3 | 15% cubic |
| Both logo projects | Bambu Lab A1 mini | Bambu PLA Basic | 3 | 1 / 3 | 15% grid |
| ArUco cube and walls | Bambu Lab A1 | Generic PLA | 3 | 4 / 3 | 15% grid |
| Colored figures | Bambu Lab A1 | Generic PLA | 2 | 4 / 3 | 15% grid |

## Practice objects

Box 7 contains **17 additional pieces**. Print one copy of each project for the full set.

| Project | Contents | Pieces |
|---|---|---:|
| [ArUco cube 3MF](../printing_parts/3mf/aruco_cube.3mf) | 1 cube and 6 marker walls | 7 |
| [Colored figures 3MF](../printing_parts/3mf/colored_figures.3mf) | 3 cubes, 3 cylinders, 3 hex nuts and 1 cone | 10 |

![Bambu Studio previews of the six SO-ARM101 projects](../printing_parts/3mf/3mf%20files%20preview.PNG)
