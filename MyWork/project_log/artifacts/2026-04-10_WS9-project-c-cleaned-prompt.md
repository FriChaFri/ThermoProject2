# WS9 Cleaned Prompt

```text
You are helping with ME 401 Project 2, Project C.

I am comparing the Otto, Diesel, Brayton, and Rankine cycles for a cargo or delivery drone application. I already have a systems map and pseudocode, and now I need a real baseline Python script for Workshop 9.

Please write a beginner-friendly but well-structured Python script that:

1. Uses clearly labeled assumptions at the top of the file.
2. Compares Otto, Diesel, Brayton, and Rankine at one baseline design point each.
3. Calculates at minimum:
   - thermal efficiency
   - one additional comparable performance metric such as net specific work
4. Stores the results in a structured table that can be saved to disk.
5. Produces at least one clean comparison figure that I could later reuse in my report.
6. Includes a short recommendation layer that combines the thermodynamic results with brief practical notes for drone use.
7. Uses readable function-based organization with one calculation block per cycle and a common output section.
8. Keeps the model explicitly idealized and transparent rather than pretending to be a validated propulsion design.

Important constraints:
- Assume I am still learning Python, so clarity matters.
- Keep dependencies minimal and standard.
- Make the script runnable from the repo root using the local `.venv`.
- If Rankine needs property data, use a clearly documented simplified baseline approach rather than bringing in a heavy steam-property dependency unless it is truly necessary.
- Add concise comments where they help explain non-obvious calculations.

Also provide:
- a short explanation of what the code does
- a representative code snippet that shows the core structure clearly
```
