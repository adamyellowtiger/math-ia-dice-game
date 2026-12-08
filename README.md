# Math IA Python calculations

Python scripts for the 20-point, three-turn dice game. Run the scripts from the repository folder.

| IA section | Script | What it reproduces |
| --- | --- | --- |
| 2.1 and 2.3 | [worked_example.py](worked_example.py) | Exact fractions for the roll-or-bank decision at `(12, 5, 2)` |
| 2.2–2.4, 3.2, and 4 | [dice_game.py](dice_game.py) | State recurrence, fixed thresholds, one-sided derivatives, and the fair-die strategy |
| 3 | [single_turn.py](single_turn.py) | The recursive single-turn probability and the check for threshold 20 |
| 3.1–3.3 and 4 | [sensitivity_analysis.py](sensitivity_analysis.py) | The decision switch, slopes, and estimated peak |
| Figure 1 | [plot_bust_probability.py](plot_bust_probability.py) | The win-probability and strategy-advantage plots |

```sh
python worked_example.py
python dice_game.py
python single_turn.py --p 1/6 --d 20
python sensitivity_analysis.py
```

The calculation scripts use the Python standard library. The final command generates `bust_probability_grid.csv`. To reproduce Figure 1 from that file, install Matplotlib and run the plotting script.

```sh
python -m pip install matplotlib
python plot_bust_probability.py
```

The plotting script writes `bust_probability.pdf`.
