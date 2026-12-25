# Scorbi

![Scorbi, a small robot with four legs, an arm and a claw, and two big black eyes](scorbi.png)

Scorbi is a tiny pet robot for your desk. It has four legs, an arm and a claw, and 15 motors move it.

It is not built yet; the first real one is being built now. You can drive a simulation of it in your browser at [myautonomylab.com](https://www.myautonomylab.com).

## CAD

The [`cad/`](cad/) folder holds version 0.5 of the design. It may still change. All sizes are in millimetres.

- [`cad/scorbi.stl`](cad/scorbi.stl) is the whole robot, standing. Click it to turn it in 3D.
- [`cad/step/`](cad/step/) has each printed part as a STEP file, to open and edit in a CAD program.
- [`cad/stl/`](cad/stl/) has the same parts as STL files, turned the right way up for 3D printing.

| Part | What it is | How many |
|---|---|---|
| `tub` | Lower body | 1 |
| `lid` | Head shell | 1 |
| `eye` | Eye | 2 |
| `deck` | Plate inside the body that holds the electronics | 1 |
| `shelf` | Shelf above the deck | 1 |
| `hub_tray` | Tray above the deck | 1 |
| `battery_door` | Battery door | 1 |
| `hip` | Hip | 4 |
| `thigh` | Upper leg | 4 |
| `shin` | Lower leg | 4 |
| `foot` | Soft foot | 4 |
| `shoulder_mount` | Base of the arm | 1 |
| `upper_arm` | Upper arm | 1 |
| `forearm` | Forearm, with the fixed half of the claw | 1 |
| `palm_cap` | Cover for the claw motor | 1 |
| `finger` | Moving half of the claw | 1 |

## AI model

Scorbi moves with small neural networks, one for each job. Each one reads how the robot is moving and where its joints are, and answers with where each motor should go next.

| File | What it does | Motors it drives |
|---|---|---|
| [`ai/walk.onnx`](ai/walk.onnx) | Walks and turns where you steer it | The 12 leg motors |
| [`ai/sit.onnx`](ai/sit.onnx) | Sits down and stands up again | All 15 |
| [`ai/getup.onnx`](ai/getup.onnx) | Gets back on its feet after a fall | All 15 |

They learned in a physics simulation and have only run in simulation so far. They are the same networks that move Scorbi on [myautonomylab.com](https://www.myautonomylab.com). The files are in the [ONNX](https://onnx.ai) format.
