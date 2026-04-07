# 2026-04-06 WS7 and WS8 Screenshot Notes

These screenshots were staged from `input/` and organized into this folder so their contents remain traceable alongside the raw image files.

## 2026-04-06_ws7-ws8-screenshot-01.png

The screenshot titled "Example systems maps" shows three interconnected systems maps detailing processes related to feedstock properties, biogas production, and application requirements. 

1. Left map (Feedstock & Property Analysis):
- Parameters marked with * include Moisture Content, Carbon Content, Reactor Temp, Residence Time, and Pressure, grouped under "Feedstock Properties" and "Operating Conditions" feeding into "Hydrochar Yield Calculations."
- This leads to "Energy Content Analysis" then "Carbon Sequestration Analysis," all linked to equations (EQs).
- Outcomes (in red) include "Eout," "Process η," "Carbon Sequestration Potential," and "Best Feedstock or Operating Range."
- "HHV" and "Composition" are additional feedstock inputs.

2. Middle map (Biogas & CHP Energy):
- Inputs: Flow Rate, Organic Content, and Digester Efficiency (all parameter-sweep/optimizations marked *) feed into wastewater flow and digester parameters.
- Steps: "Estimate Sludge Production," "Biogas Production Estimation & Methane Fraction," and "CHP Energy Generation," linked with EQs and biogas/chp markers.
- Outputs (in red): "Electricity Generated," "Heat Recovered," "Grid Electricity % Offset," and "Emission Reduction" (linked to energy and emission factors).
- "Generation Vs Plant Demand" is an intermediate comparison step.

3. Right map (Application Requirements & Cycle Parameters):
- Inputs: Feed Type and Required Power Output max values, marked with *, feed into "Application Requirements."
- Cycle parameters (marked *): Compressor Emissions, Turbine Tin, Boiler Cond. Ps.
- These lead to "State Calculations," followed by "Heat & Work Analysis (IN, OUT)."
- Output chain (red): efficiency η → Fuel Consumption → Suitability.

Note: Parameters marked with * indicate they are used for parameter sweep/optimization. Arrows show process flows. Color coding distinguishes key categories: blue for inputs/parameters, green for formulas/EQs/estimations, red for outputs or significant outcomes.

## 2026-04-06_ws7-ws8-screenshot-02.png

The screenshot is titled "Analysis Map: Heat Transfer" and presents a flowchart with equations and annotations related to heat transfer analysis in a reactor system.

Key Elements:

1. Equations: 
   - Q_actual = C_cold × (T_cold_out - T_cold_in)
   - Q_max = C_min × (T_hot_in - T_cold_in)
   - ε (effectiveness) = Q_actual / Q_max
   - Q_net = Q_reaction - Q_loss - Q_preheat
   - Q_reaction = m_dot × HHV_feedstock × η_HTC
   - Q_loss = U × A × (T_reactor - T_ambient)
   - Q_preheat = m_dot × c_p_water × (T_reactor - T_feed)

2. Annotations:
   - "Governing Equations" label for the main formulas.
   - Explanation of heat exchanger effectiveness and reactor thermal energy balance.
   - ASSUMPTIONS section: States the ε-NTU method assumes steady-state, no phase change in the heat exchanger, constant flow rates, suitable for first-pass model; Fouling is neglected but noted as a real concern.
   - Candidates for modeling or consideration include reactor heat loss, feedstock preheating energy cost, heat exchanger effectiveness for internal recovery, and ambient temperature effects.

3. Structure: The map uses boxes connected by arrows showing relationships and flow of calculations, emphasizing how each variable fits into the overall heat transfer analysis.

The diagram systematically links heat transfer concepts and equations used to evaluate reactor thermal energy balance and heat exchanger performance with practical assumptions and considerations for real systems.

## 2026-04-06_ws7-ws8-screenshot-03.png

The course screenshot titled "Analysis Map: Fluid Mechanics" presents a flowchart detailing the calculation of pressure differences and pump load in slurry systems. 

Key elements include:

1. **Equations:**
   - ΔP_friction estimated by the Darcy-Weisbach equation: \( f \times (L/D) \times (\rho \times v^2 /2) \).
   - Total pressure difference: \( \Delta P = \Delta P_{\text{friction}} + \Delta P_{\text{pressure elevation}} \) (pump must overcome reactor pressure).
   - Pump power: \( W_{\text{pump}} = (m\_dot\_slurry \times \Delta P) / (\rho_{\text{slurry}} \times \eta_{\text{pump}}) \).

2. **Terminology/Labels:**
   - Governing Equations (noted with an orange box).
   - Slurry Pump Parasitic Load.
   - Fluid Mechanics.

3. **Assumptions, outlined in boxes:**
   - Slurry rheology note: Organic slurries usually non-Newtonian above ~15% solids by mass; the friction factor uses a Newtonian assumption valid for lower solids concentrations and needs review if solids > ~15%.
   - Pump efficiency (η_pump): Suggested range 0.6–0.7 for first-pass pump estimates.
   - Autogenous pressure depends on temperature; requires saturation pressure at the chosen HTC operating temperature, retrievable from steam tables.
   - Pipe geometry (L, D) is a design parameter with initial estimates suggesting compact skid layout, ~10–15 m total pipe run, diameter sized for ~1–3 m/s slurry velocity.

4. **Flow direction:**
   - The flowchart shows pressure drop estimation leading to pump power calculation, with subprocess notes on slurry pump load and relevant fluid mechanics principles.

Overall, the slide consolidates fluid mechanics equations and practical assumptions critical for slurry pumping system design and analysis, emphasizing pressure drop calculation, pump efficiency, slurry rheology, and piping considerations.

## 2026-04-06_ws7-ws8-screenshot-04.png

The screenshot is titled "System Map: Design Modules" and consists of two main content columns alongside three images on the left. The images depict two different airship designs (one labeled "Airlander") and a cutaway diagram of an airship module structure.

The right side is divided into two design modules: 

1. **Module 1: Payload**
   - Primary Equations: 
     - Buoyant force: F_b = (ρ_air - ρ_lift_gas) × V_envelope × g
     - Net lift: F_net = F_b - M_airship_empty × g
     - Payload budget: M_payload = F_net / g
     - Module count: N_modules = floor(M_payload / M_per_module)
   - Hydrogen Offtake:
     - ΔM_H2_vented = mass of hydrogen vented after deployment
     - ΔF_b_lost = ΔM_H2_vented × (ρ_air - ρ_H2) × g
     - E_H2_gained = ΔM_H2_vented × LHV_H2
   - Inputs: Envelope volume (m³), lift gas identity (H2 or He), airship empty mass (kg), module mass estimate (kg/module)
   - Outputs: Maximum module count N, feasible throughput range (kg/hr), hydrogen offtake energy vs. buoyancy cost curve

2. **Module 2: Reactor Thermal Balance**
   - Primary Equations:
     - Q_net = Q_reaction - Q_loss - Q_preheat_net
     - Q_reaction = m_dot × HHV_feedstock × η_HTC
     - Q_loss = U × A_reactor × (T_reactor - T_ambient)
     - Q_preheat = m_dot × moisture_fraction × c_p_water × (T_reactor - T_feed)
     - Q_preheat_net = Q_preheat × (1 - ε) [after heat exchanger recovery]
   - Inputs: m_dot (from Module 1), HHV, η_HTC (from literature per feedstock), moisture fraction (0.40–0.80), T_reactor (180–250°C design), U (estimated W/m²-K), A_reactor (from Module 3 geometry), ε (from Module 4), T_ambient, T_feed
   - Outputs: Q_net (kW) as function of moisture and throughput, crossover moisture threshold (Q_net = 0 boundary), minimum η_HTC for self-sufficiency at each moisture level
   - Note: Key parameters HHV (kJ/kg dry) and η_HTC must be sourced from literature for municipal food waste and sewage sludge.

The bottom right includes a Boise State University logo (stylized orange "B"). The page number "8" appears near the top right corner.

## 2026-04-06_ws7-ws8-screenshot-05.png

The screenshot is from a course slide titled "System Map: Design Modules" specifically focusing on "Module 3 Pressure Vessel." 

Content is organized into three main blocks:

1. **Left Block (Primary equations and parameters):**
   - Primary equations:
     - Hoop stress: σ_hoop = P × r / t
     - Required thickness: t = P × r / (σ_allowable × η_weld)
     - Vessel mass formula for cylindrical shell: M_vessel = ρ_steel × 2π × r × L × t
   - Notes that end caps add approximately 15–20% to shell mass as a first-pass estimate.
   - Definitions for terms used:
     - P = autogenous pressure at T_reactor from steam tables (Pa)
     - r = inner radius of vessel (m)
     - σ_allowable = yield strength / safety factor, for 316 stainless steel: σ_yield ≈ 205 MPa, safety factor 3–4, resulting in σ_allowable ≈ 50–68 MPa
     - η_weld = weld efficiency factor, typically 0.85 for radiographed welds
     - ρ_steel ≈ 8000 kg/m³

2. **Right Block (Inputs, Outputs, and Key Tension):**
   - Inputs:
     - T_reactor (sets pressure P via steam tables)
     - Vessel geometry (r, L)
     - Material selection (σ_yield, density)
     - Safety factor
     - Weld efficiency
   - Outputs:
     - Wall thickness t (mm)
     - Vessel mass M_vessel (kg)
     - Vessel mass as a function of reactor temperature T_reactor
     - How vessel mass changes module count, which feeds back into Module 1
   - Key Tension:
     - Higher T_reactor leads to higher pressure → thicker walls → heavier vessel → fewer modules per airship.
     - This coupling must be explicit.
     - Design decision involves balancing operating temperature to optimize reaction kinetics against structural mass penalty.

3. **Top Right image:**
   - Photograph of a large cylindrical pressure vessel, representing a real-world example of the module design.

Slide is numbered "9" in the top right and has a logo resembling an orange "B" in the bottom right. The slide background is blue with white text on black boxes for the main textual content.

## 2026-04-06_ws7-ws8-screenshot-06.png

The screenshot is titled "System Map: Design Modules" and is divided into three main sections:

1. Left Section: Visuals and application areas of Hydrochar.
- Central image labeled "Application of Hydrochar" with spokes radiating out to various uses:
  - Water Remediation (image of water tap)
  - Bio-refinery (industrial plant)
  - Energy Production (solar panels and wind turbines)
  - Activated Carbon (black powder)
  - Soil Amendment (soil and hand with soil)
  - Supercapacitors (electronic components)
  - Carbon Sequestration (trees and carbon cycle)
  - Solid Fuel Production (pellets)
- Below these, three images show relevant physical equipment or systems: a tubular system, a reactor tank, and a set of blue industrial pumps.

2. Center Section: Module 4 - Heat Exchanger Efficiency.
- Heading: "Module 4 Heat Exchanger Efficiency"
- Provides "Primary equations (ε-NTU method)":
  - ε = Q_actual / Q_max
  - Q_max = C_min × (T_hot_in - T_cold_in)
  - C = m_dot × c_p for each stream
  - C_min = min(C_hot, C_cold)
  - Q_recovered = ε × C_min × (T_hot_in - T_cold_in)
- Inputs listed: design parameter ε (0.0–0.85), temperatures T_hot_in, T_cold_in, mass flow rate m_dot, heat capacity c_p (~4.18 kJ/kg·K for water streams)
- Outputs described: Q_recovered (kW), minimum ε to close energy balance, sensitivity to fouling (ε degradation), baseline Q_net at ε=0 vs. realistic ε=0.70
- Assumptions: steady-state counterflow, no phase change, constant flow, fouling neglected.

3. Right Section: Module 5 - Self-Sufficiency Integration.
- Heading: "Module 5 Self-Sufficiency Integration"
- Presents the governing inequality assembled from Modules 2, 3, 4:
  - Q_net(moisture, m_dot, T_reactor, ε) ≥ W_pump + W_auxiliary
- Pump work equation from slurry mechanics:
  - W_pump = m_dot × ΔP / (ρ_slurry × η_pump)
- Additional notes on pressure drop ΔP dominated by reactor pressurization and friction via Darcy-Weisbach equation.
- Parameters: η_pump = 0.65 (pump efficiency), slurry density ~950–1100 kg/m³, W_auxiliary estimated at 5–10% of Q_net for instrumentation, controls, and communication.
- Output: 2D feasibility surface in moisture content × throughput space showing:
  1. Self-sufficient operating region
  2. Boundary where Q_net = W_pump + W_auxiliary
  3. Sensitivity to ε and T_reactor as parameter shifts.
- Notes this surface is the primary technical deliverable of the project.

Bottom right corner features a Boise State University logo (stylized orange "B").

The slide number 10 is visible in the top right corner.

## 2026-04-06_ws7-ws8-screenshot-07.png

The screenshot is titled "Pseudo Code," with a slide number 11 in the top right corner and a Boise State University "B" logo in the bottom right.

The main content is a flowchart diagram labeled "Pseudo Code Analysis Modules." It contains a sequence of interconnected rectangular modules:

1. "Pressure Vessel Mechanical" 
   - Output: "Mass of vessel (T, r)"
   - Arrow leading to the next module.
   
2. "Payload & Buoyancy Feasibility"
   - Output: "Mass Flow rate N vessels"
   - Arrow leading to the next module.
   
3. "Reactor Thermal Energy Balance"
   - output: "crossover moisture state"
   - Arrow leading to the next module.
   
4. "Heat Exchanger + Pump Analysis" (appears twice, the second instance below the first, likely indicating iteration or feedback)

5. "System Optimization"
   - Output: "mass flow rate x moisture content surface plot"

A dashed pink border highlights the first three modules as a group.

This diagram outlines a stepwise pseudo code logic flow for analyzing system components focusing on mechanical, buoyancy, thermal energy balance, heat exchanger, pump analysis, and culminating in system optimization with detailed outputs at each stage.
