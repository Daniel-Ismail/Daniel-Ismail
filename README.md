<img src="assets/hero.svg" width="100%" alt="The name Daniel Ismail drawn as a copper pour and coloured by voltage drop as 10 A flows from J1 to J2">

I'm a hardware engineer. I design PCBs and write the firmware that runs on them, with most of my attention on signal integrity, power integrity and EMC. At Mining Sentry I work on electronics for heavy industry, where a board has to keep working long after it leaves the bench.

The banner is a real DC solve: my name as 1 oz copper, 10 A in at J1 and out at J2. The [script](tools/hero.py) checks itself against a plain copper strip before it draws anything.

## CopperEM

**[CopperEM](https://github.com/Daniel-Ismail/copperEM)** tells you whether the copper on your KiCad board can carry the current you're asking of it. It solves DC voltage drop and power-delivery impedance on the actual layout, then names the spot that fails and suggests a fix.

<a href="https://github.com/Daniel-Ismail/copperEM"><img src="assets/copperem-3d.png" width="100%" alt="CopperEM 3D view of a power plane coloured by current density, with overloaded vias labelled"></a>

A solver is only useful if you can trust it, so its results are checked against answers that don't come from the solver:

| Check | Compared with | Agreement |
|---|---|---|
| Copper strip resistance | ρL / wt | within 0.5 % |
| Via into a plane | barrel resistance plus radial spreading | within 0.12 % |
| Anti-resonance peak, Q ≈ 50 | parallel tank, closed form | within 0.01 % |
| Plane capacitance | ε₀εᵣA / d | within 1 % |

The engine is Python, the desktop app is Tauri and React, and it links to a running KiCad 10. The source is public to read, and the licence allows free use, including commercial work.

## Other work here

- **[SitKind](https://github.com/Daniel-Ismail/sitkind)** is a Windows app that watches your posture through the webcam and reminds you to move. Video never leaves the computer and is never saved. It's an engineering prototype.
- **[FALCON_H7](https://github.com/Daniel-Ismail/FALCON_H7)** is an STM32H755 board in Altium with Ethernet, SDRAM, QSPI flash, eMMC, CAN FD, USB and audio. It's at the schematic stage.

## Writing

I explain board-level physics on LinkedIn, usually with numbers and an animation. My posts have passed 1.1 million impressions.

<a href="https://www.linkedin.com/feed/update/urn:li:activity:7529070867725623296/"><img src="assets/stackup.gif" width="100%" alt="Animation of return current crossing between the ground and power planes beside a signal via"></a>

- [Stack-up is the cheapest EMI fix you will make](https://www.linkedin.com/feed/update/urn:li:activity:7529070867725623296/)
- [Your signal does not travel through the copper](https://www.linkedin.com/feed/update/urn:li:activity:7478550482416726016/)
- [How impedance mismatch overdrives a 3.6 V pin](https://www.linkedin.com/feed/update/urn:li:activity:7493147939104546816/)
- [Why your TVS diode probably isn't protecting anything](https://www.linkedin.com/pulse/esd-illusion-why-your-tvs-diode-probably-isnt-anything-daniel-ismail-kjfec/)
- [Why critical firmware should avoid recursion](https://www.linkedin.com/pulse/why-should-we-never-use-recursion-critical-system-daniel-ismail-djcvc/)

Two of my papers were accepted at ICETEC 2026: one measures equal-value against decade-value decoupling capacitor banks, the other a dual-band U-slot patch antenna on FR-4.

## Tools I use

KiCad and Altium for boards. C on STM32 for firmware. Python and ngspice for simulation. An oscilloscope, a spectrum analyser and a VNA for finding out what the board actually does.

## Get in touch

If you have a board that needs a design review, or one that's misbehaving, message me on [LinkedIn](https://www.linkedin.com/in/daniel-ismail).
