<img src="assets/hero.svg" width="100%" alt="Daniel Ismail, hardware engineer. PCB design, embedded firmware, signal and power integrity. The name is drawn as a copper pour, coloured by voltage drop.">

I design PCBs and write the firmware that runs on them, with most of my attention on signal integrity, power integrity and EMC. At Mining Sentry I work on electronics for heavy industry, where a board has to keep working long after it leaves the bench.

**[LinkedIn](https://www.linkedin.com/in/daniel-ismail)** &nbsp;|&nbsp; **[CopperEM](https://github.com/Daniel-Ismail/copperEM)** &nbsp;|&nbsp; **[Writing](#writing)** &nbsp;|&nbsp; **[Publications](#publications)**

## CopperEM

**Find out whether your copper can carry the current before you order the board.** [CopperEM](https://github.com/Daniel-Ismail/copperEM) solves voltage drop and power-delivery impedance on the real layout of a KiCad board, names the spot that fails and suggests a fix.

<a href="https://github.com/Daniel-Ismail/copperEM"><img src="assets/copperem-board.webp" width="100%" alt="Top copper of a real board with its 5 V rail coloured by voltage drop. The drop at connector J3 is 55.5 mV against a 50 mV budget."></a>

<table>
<tr>
<td width="50%" valign="top">

<img src="assets/copperem-3d.png" width="100%" alt="A power plane in 3D, coloured by current density, with overloaded vias labelled">

<b>Current density in 3D</b><br>
Where current crowds on a plane, and which vias carry more than their limit.

</td>
<td width="50%" valign="top">

<img src="assets/copperem-impedance.svg" width="100%" alt="Impedance of the 5 V rail from 100 kHz to 1 GHz, reaching 114 milliohms at 100 MHz against a 100 milliohm target">

<b>Impedance against a target</b><br>
What the load sees from 100 kHz to 1 GHz, and where it goes over.

</td>
</tr>
</table>

A solver is only useful if you can trust it, so its results are checked against answers that don't come from the solver:

| Check | Compared with | Agreement |
|:---|:---|---:|
| Copper strip resistance | ρL / wt | within 0.5 % |
| Via into a plane | barrel resistance plus radial spreading | within 0.12 % |
| Anti-resonance peak, Q ≈ 50 | parallel tank, closed form | within 0.01 % |
| Plane capacitance | ε₀εᵣA / d | within 1 % |

Python engine, Tauri and React desktop app, live link to KiCad 10. The source is public to read, and the licence allows free use, including commercial work.

<sub>The board and the impedance plot show the 5 V rail of <a href="https://github.com/antmicro/kria-k26-devboard">Antmicro's open-source Kria K26 devboard</a>, with load currents estimated from datasheets and default capacitor models. The 3D view shows CopperEM's own demo board.</sub>

## More projects

<table>
<tr>
<td width="50%" valign="top">

<a href="https://github.com/Daniel-Ismail/FALCON_H7"><img src="assets/falcon-h7.svg" width="100%" alt="Block diagram: an STM32H755 connected to Ethernet, SDRAM, QSPI flash, eMMC, CAN FD, USB, audio and JTAG"></a>

<b><a href="https://github.com/Daniel-Ismail/FALCON_H7">FALCON_H7</a></b><br>
A dual-core STM32H755 board designed in Altium. Currently at the schematic stage.

</td>
<td width="50%" valign="top">

<a href="https://github.com/Daniel-Ismail/sitkind"><img src="assets/sitkind.svg" width="100%" alt="An upper-body skeleton easing from a slouch to an upright posture"></a>

<b><a href="https://github.com/Daniel-Ismail/sitkind">SitKind</a></b><br>
A Windows app that watches your posture through the webcam and reminds you to move. Video is never saved or uploaded. Engineering prototype.

</td>
</tr>
</table>

## Tools

<img src="assets/toolbox.svg" width="100%" alt="Tools drawn as a four-layer board stack-up. Design: KiCad, Altium. Firmware: C on STM32. Simulation: Python, ngspice. Measurement: oscilloscope, spectrum analyser, VNA.">

## Writing

I explain board-level physics on LinkedIn, usually with numbers and an animation. My posts have passed **1.1 million impressions**.

<a href="https://www.linkedin.com/feed/update/urn:li:activity:7529070867725623296/"><img src="assets/stackup.gif" width="100%" alt="Animation of return current crossing between the ground and power planes beside a signal via"></a>

| Post | The short version |
|:---|:---|
| [Stack-up is the cheapest EMI fix you will make](https://www.linkedin.com/feed/update/urn:li:activity:7529070867725623296/) | When a signal changes layers, keep it on either side of the same ground plane. |
| [Your signal does not travel through the copper](https://www.linkedin.com/feed/update/urn:li:activity:7478550482416726016/) | The copper guides it. The dielectric sets the speed. |
| [How impedance mismatch overdrives a 3.6 V pin](https://www.linkedin.com/feed/update/urn:li:activity:7493147939104546816/) | Ringing comes from the edge rate, not the clock frequency. |
| [Why your TVS diode probably isn't protecting anything](https://www.linkedin.com/pulse/esd-illusion-why-your-tvs-diode-probably-isnt-anything-daniel-ismail-kjfec/) | A few millimetres of trace can add more voltage than the diode clamps. |
| [Why critical firmware should avoid recursion](https://www.linkedin.com/pulse/why-should-we-never-use-recursion-critical-system-daniel-ismail-djcvc/) | Loops use fixed memory and run in predictable time. |

## Publications

Both accepted at ICETEC 2026, the International Conference on Emerging Technologies in Electronics Communication, UTeM, Melaka.

1. *Experimental Comparison of Equal-Value and Decade-Value Decoupling Capacitor Banks: Antiresonance and Selective Damping*
2. *Design and Experimental Characterization of a Single-Layer Dual-Band U-Slot Microstrip Patch Antenna on FR-4 for L-Band and 2.4-GHz WLAN Applications*

## Get in touch

If you have a board that needs a design review, or one that's misbehaving, [message me on LinkedIn](https://www.linkedin.com/in/daniel-ismail).

<details>
<summary>How the banner works</summary>
<br>

It's a real DC solve, not a gradient. The letters are 1 oz copper joined by traces, with 10 A in at J1 and out at J2. [hero.py](tools/hero.py) solves the voltage across the copper, colours it, and traces the paths the current takes. Before drawing, it prints its answer for a plain copper strip next to the closed-form value, and it re-solves the name at half the mesh size to show how little the result moves.

</details>
