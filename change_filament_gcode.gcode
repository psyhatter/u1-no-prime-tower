;===== date: 20261003 =====================
; Change Tool[previous_extruder] -> Tool[next_extruder] (layer [layer_num])
; max_layer_z [max_layer_z]
; max_print_height [max_print_height]
; print_sequence [print_sequence]

{
local move_z = 1.5;
local max_speed_toolchange = 350.0;
local wait_for_extruder_temp = true;
position[2] = position[2] + 2.0;
local speed_toolchange = max_speed_toolchange;

if travel_speed < max_speed_toolchange then
      speed_toolchange = travel_speed;
endif

if print_sequence == "by object" then

    move_z = max_print_height;
    if max_layer_z < ((max_print_height - z_offset) - 2) then
        move_z = z_offset + min(((max_layer_z - z_offset) + 2), max_print_height);
    endif

"G90
G1 Z" + move_z + " F600
";

else

"G91
G1 Z" + move_z + " F600
G90
";

endif
"G1 F" + (speed_toolchange * 60) + "
";
local ntp_do = false;
if (not enable_prime_tower) and (layer_num >= 0) and (previous_extruder >= 0) and (previous_extruder != next_extruder) then
    ntp_do = true;
endif
local ntp_temp = temperature[next_extruder];
if layer_num == 0 then
    ntp_temp = first_layer_temperature[next_extruder];
endif
local ntp_heat = "M109";
if ntp_do then
    ntp_heat = "M104";
endif
if wait_for_extruder_temp and not((layer_num < 0) and (next_extruder == initial_tool)) then
      "
";
      "; " + layer_num + "
";
      if layer_num == 0 then
            ntp_heat + " S" + first_layer_temperature[next_extruder] + " T" + next_extruder + "
";
      else
            ntp_heat + " S" + temperature[next_extruder] + " T" + next_extruder + "
";
      endif
endif
"M400" + "
";
"T" + next_extruder + "
";
if filament_type[next_extruder] == "PVA" then
"SET_VELOCITY_LIMIT ACCEL=3000
";
else
endif
if previous_extruder != next_extruder and initial_extruder != next_extruder then
"SM_PRINT_PREEXTRUDE_FILAMENT INDEX=" + next_extruder + "
";
endif
if toolchange_count == 1 then
    global ntp_primed = repeat(64, 0);
endif
if ntp_do then
    local fil_area = 3.14159 * filament_diameter[next_extruder] * filament_diameter[next_extruder] / 4.0;
    local purge_mm = max(3.0, filament_minimal_purge_on_wipe_tower[next_extruder] / fil_area);
    if filament_minimal_purge_on_wipe_tower[next_extruder] == 0 then
        purge_mm = 5.0;
    endif
    local purge_f = 60.0 * min(6.0, max(1.5, 0.6 * filament_max_volumetric_speed[next_extruder] / fil_area));
    if filament_type[next_extruder] == "TPU" or filament_type[next_extruder] == "PEBA" or filament_type[next_extruder] == "FLEX" then
        purge_f = 120.0;
    endif
    local unretract = 0.0;
    if ntp_primed[next_extruder] == 1 then
        unretract = new_retract_length_toolchange;
    endif
"; NO_TOWER_PURGE T" + next_extruder + " purge=" + purge_mm + "mm unretract=" + unretract + "mm
";
"; EXTERNAL_PURGE " + (purge_mm + 0.00001) + "
";
"SAVE_GCODE_STATE NAME=no_tower_purge
MOVE_TO_DISCARD_FILAMENT_POSITION
M83
";
"M109 S" + ntp_temp + "
";
    if unretract > 0 then
"G1 E" + unretract + " F1800
";
    endif
"G1 E" + purge_mm + " F" + purge_f + "
";
    local post_retract = unretract;
    if post_retract < 0.5 then
        post_retract = 0.5;
    endif
"G1 E-" + post_retract + " F1800
M400
M106 S255
G4 P5000
M400
";
"INNER_CUTOFF_BASE_DISCARD
INNER_ROUGHLY_CLEAN_NOZZLE_BASE_DISCARD ACTION=4
INNER_DISCARD_FILAMENT_BASE_DISCARD
MOVE_TO_XY_IDLE_POSITION_EXTRUDER
M107
";
"G90
G1 Z" + (max_layer_z + 1.5) + " F600
";
"RESTORE_GCODE_STATE NAME=no_tower_purge MOVE=1 MOVE_SPEED=" + speed_toolchange + "
; NO_TOWER_PURGE_END
";
endif
ntp_primed[next_extruder] = 1;
"G90
";
}