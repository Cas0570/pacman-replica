# FIDELITY AUDIT — MECHANICS vs. tests (T704)

Audit of 2026-12-08. For every MECHANICS section: which tests cover its rules,
which gaps were found and closed, the (est.) values still to be judged in play,
and the deviations from the arcade that remain on purpose.

How the map was made: every `# MECHANICS x.y` citation in `tests/` was collected
per test function (citations above a function count for it; module-level ones
count for the file), then each section's rules were checked against the cited
tests by hand. Tests that cover a rule without citing it are listed as
"(no citation)". To refresh the map, cite new tests with their section; the
detail list below is ordered like MECHANICS.

## 1 Summary

| § | Topic | Status | Main test files |
|---|---|---|---|
| 0 | Units, center point, sub-pixel steps, direction orders | covered | config/test_constants, core/test_direction, core/test_geometry, domain/actors/test_actor |
| 1.1 | Layout file | covered | domain/test_maze_data, domain/test_maze, domain/test_pellets |
| 1.2 | Key locations | covered | config/test_constants, ghosts/test_personalities, domain/test_world |
| 1.3 | Tunnel, no-up tiles, house | covered; **2 tests added** (player not slowed in the tunnel; eyes ignore no-up tiles) | domain/test_maze, ghosts/test_navigation, ghosts/test_states, actors/test_player |
| 1.4 | Passability | covered | domain/test_maze, ghosts/test_states (house paths) |
| 2.1 | Tick order | covered (steps 2, 5, 6 cited; 3/4/7 via world and flow tests) | domain/test_world, domain/test_world_flow, domain/test_replay |
| 2.2 | Phases, new life, new level | covered; **2 tests added** (bonus removed on death and on level end) | domain/test_game_flow, domain/test_world_flow, scenes |
| 2.3 | Level counter | covered | domain/test_game_flow, domain/test_levels, domain/test_world_flow |
| 3.1 | Level table: speeds, Elroy, fright | covered; **1 test added** (every row 1–21+ checked against the MECHANICS table; before: 5 sample rows) | domain/test_levels |
| 3.2 | Bonus items | covered; **1 test added** (every level range checked against the MECHANICS table) | domain/test_levels, domain/test_bonus, domain/test_enums |
| 4.1–4.4 | Input buffer, stopping, reversing, cornering | covered | actors/test_player |
| 4.5 | Eating pauses | covered; **1 test added** (ghosts keep moving during the pause) | domain/test_world, actors/test_player |
| 4.6 | Player speed | covered | actors/test_player, domain/test_world |
| 5.1–5.3 | Look-ahead, target choice, no self-reversal | covered | ghosts/test_ghost, ghosts/test_navigation |
| 5.4 | Forced reversals | covered | ghosts/test_states, domain/test_world, domain/test_mode_controller |
| 5.5 | Ghost speed priority (all 6 rules) | covered | ghosts/test_states, ghosts/test_elroy, ghosts/test_eyes |
| 6.1–6.5 | Scatter and chase targets | covered | ghosts/test_personalities, domain/test_world |
| 6.6 | Elroy | covered | ghosts/test_elroy, domain/test_world, domain/test_game_flow |
| 7 | Scatter/chase schedule | covered | domain/test_mode_controller, domain/test_levels, domain/test_world |
| 8.1–8.4 | Fright, random choice, flashing, eating ghosts | covered | domain/test_fright, ghosts/test_states, ghosts/test_navigation, domain/test_collision |
| 9.1–9.6 | Eyes and the ghost house | covered | ghosts/test_eyes, ghosts/test_states, domain/test_ghost_house |
| 10 | Collisions | covered | domain/test_collision, domain/test_world |
| 11.1–11.3 | Points, lives, bonus item | covered | domain/test_scoring, domain/test_bonus, domain/test_world_bonus, rendering/test_hud_view |
| 12 | Bug fixes | covered (all 4 rows, see 4) | ghosts/test_personalities, domain/test_collision, domain/test_ghost_house, domain/test_game_flow |
| 13 | Out of scope | n/a (nothing to test) | — |
| 14 | (est.) values | covered; **2 tests added** (the main table matches `config/constants.py`; the presentation table matches its modules, D-049); all values kept after play-test | config/test_constants |

## 2 Gaps found and closed in T704

| § | Rule | New test |
|---|---|---|
| 1.3 | "The player is not slowed" on tunnel tiles | `tests/domain/actors/test_player.py::test_player_is_not_slowed_on_tunnel_tiles` |
| 1.3, 9.1 | Eyes ignore no-up tiles | `tests/domain/actors/ghosts/test_states.py::test_eyes_plan_ignores_no_up_tiles` |
| 3.1 | Every row of the level table matches `domain/levels.py` (was 5 sample rows) | `tests/domain/test_levels.py::test_every_level_row_matches_the_mechanics_table` |
| 3.2 | Every bonus row matches `domain/levels.py` | `tests/domain/test_levels.py::test_every_bonus_row_matches_the_mechanics_table` |
| 4.5 | Ghosts keep moving during eating pauses | `tests/domain/test_world.py::test_ghosts_keep_moving_during_the_eating_pause` |
| 11.3, 2.2 | Bonus item removed when the player dies | `tests/domain/test_game_flow.py::test_an_active_bonus_disappears_when_the_player_dies` |
| 11.3, 2.2 | Bonus item removed when the level ends | `tests/domain/test_game_flow.py::test_an_active_bonus_disappears_when_the_level_ends` |
| 14 | Every listed (est.) constant exists with the listed value | `tests/config/test_constants.py::test_section_14_matches_the_constants`, `::test_section_14_presentation_values_match_their_modules` (T704 feedback) |

The new section-14 test found one doc mismatch: MECHANICS 14 named the flash
constant `FRIGHT_FLASH_PERIOD_TICKS`; `config/constants.py` (user-supplied) calls
it `FRIGHT_FLASH_TICKS_PER_FLASH`. The MECHANICS row now uses the code's name
(D-048); the value (14) is unchanged.

## 3 (est.) values: play-test review

None of these come from the source; each is a named constant and may be tuned
by feel. The user play-tested them and kept every value as it is (2026-12-08,
D-049); a later change goes into DECISIONS and MECHANICS 14.

| Constant | Value | § | What to watch in play | Verdict |
|---|---|---|---|---|
| `READY_NEW_GAME_TICKS` | 240 (4 s) | 2.2 | READY! before the first life; actors appear halfway | kept |
| `READY_TICKS` | 120 (2 s) | 2.2 | READY! after a death and before each new level | kept |
| `GHOST_EATEN_FREEZE_TICKS` | 60 (1 s) | 2.2, 8.4 | freeze while the ghost points are shown | kept |
| `DEATH_FREEZE_TICKS` | 60 (1 s) | 2.2 | freeze with ghosts visible after being caught | kept |
| `DEATH_ANIMATION_TICKS` | 90 (1.5 s) | 2.2 | death animation length | kept |
| `LEVEL_CLEAR_FREEZE_TICKS` | 60 (1 s) | 2.2 | freeze after the last pellet | kept |
| `MAZE_FLASH_TICKS` | 96 (4 flashes) | 2.2 | maze flashing at level end | kept |
| `GAME_OVER_TICKS` | 180 (3 s) | 2.2 | GAME OVER text before the title | kept |
| `EYES_SPEED_PCT` | 160 % | 5.5 | how fast eaten ghosts return home | kept |
| `HOUSE_SPEED_PCT` | 50 % | 5.5, 9.6 | ghosts bouncing and leaving the house | kept |
| `FRIGHT_FLASH_TICKS_PER_FLASH` | 14 (7 + 7) | 8.3 | flash rhythm at the end of a fright | kept |
| `HOUSE_BOUNCE_PX` | 4 | 9.2 | bounce height of waiting ghosts | kept |
| `BONUS_POINTS_DISPLAY_TICKS` | 120 (2 s) | 11.3 | bonus points shown after a pickup | kept |
| `ENERGIZER_BLINK_TICKS` | 10 | rendering | energizer blink rate | kept |
| `ONE_UP_BLINK_TICKS` | 16 | rendering | 1UP label blink rate (in-game HUD only) | kept |
| `RNG_SEED` | 1980 | 8.2 | any fixed int; only changes the fright patterns | kept |
| Bonus removed on death | (est. rule) | 11.3 | the bonus item vanishes when the player is caught | kept |

Presentation/audio-only (est.) values, listed in their own MECHANICS 14 table
since D-049 (they live next to the code that uses them, not in `config/constants.py`):

| Constant | Value | Where | Note |
|---|---|---|---|
| `SIREN_LEVEL_LIMITS` | ≤160/100/60/20 pellets → siren 2/3/4/5 | `audio/sound_manager.py` | siren pitch steps (T602); kept |
| `PROMPT_BLINK_TICKS` | 30 | `scenes/title_scene.py` | "PRESS ENTER" blink on the title (T701); kept |
| `ATTRACT_*_TICKS` (7 constants) | header 30, name 30, nickname 30, ghost step 120, replace step 90 (second language, per ghost row), legend delay 30, chase delay 30 | `scenes/title_scene.py` | title timeline `TitleStage`: names (first language), legend, chase, names (second language), legend, chase, PRESS ENTER (T710/T711, D-057 am. 9); new (est.) |
| `CHASE_*` (7 constants in `rendering/attract_chase.py`) | row 20 (between the ghost list and the legend), energizer col 4, spacing 18 px, frightened 1 px per 2 ticks, freeze 30, end pause 90 ticks, then `finished` (plays once) | `rendering/attract_chase.py` | title energizer chase (T711, D-059); new (est.), not in MECHANICS 14 |

`test_section_14_presentation_values_match_their_modules` checks this table
against the two modules.

## 4 Remaining deviations from the arcade

Deliberate, from MECHANICS 12 (D-003, "mechanics 1:1, bugs fixed"):

| Arcade behaviour | Ours | Test |
|---|---|---|
| "N tiles ahead" facing UP also shifts N tiles left | straight up only | `test_ambusher_targets_four_tiles_ahead`, `test_flanker_pivot_is_two_tiles_ahead` |
| Player and ghost swapping tiles pass through each other | swap collides | `test_swapping_tiles_touches`, `test_head_on_swap_kills_the_player` |
| Global house counter can trap ghosts | off at 32 regardless | `test_global_counter_switches_off_at_32_even_if_shy_left_before`, `test_bug_fix_keeps_a_revived_ghost_from_being_trapped` |
| Level 256 split screen | unbounded counter | `test_the_level_counter_keeps_counting` |

Modelling choices that differ from the arcade's implementation but aim at the
same behaviour:

| What | Why | Decision |
|---|---|---|
| Fixed 60 Hz ticks, speeds converted from px/s (arcade ≈ 60.6 Hz) | real-time speeds and timers stay right; per-frame step counts differ by about 1 % | D-005 |
| Seeded `random.Random` for frightened ghosts instead of the ROM-based generator | same class of behaviour (deterministic, pattern-friendly) without the ROM; patterns differ from the arcade's | D-008 |
| No separate "dot-eating" speeds; 1/3-tick eating pauses instead | the table's dot speeds are the effect of the pauses | D-007 |
| Starting lives are a user setting from 1 to 5 (settings screen) | the default stays `STARTING_LIVES` = 3 (MECHANICS 11.2), so default play, tests and replay hashes are unchanged; recordings store the value | D-062 |

Interpretations where MECHANICS is silent (arcade order not verified):

| What | Our reading | Decision |
|---|---|---|
| Eating the last pellet | ends the tick at once: no ghost move or collision that tick, so the level clears even if a ghost would catch the player; kept as the most arcade-faithful reading (everything freezes the moment the maze is cleared) | D-044, D-049 |
| Ghosts leaving the house | collide like roaming ghosts (lethal, or edible when frightened) | D-040 |
| Idle timer after a life lost | keeps running (9.5 names only pellets as a reset) | D-036 |
| Second bonus (170 pellets) after a death | still spawns; each spawn once per level | D-043 |
| Eyes inside the house | keep eyes speed until they revive (5.5 rule 1 before rule 2) | D-038 |
| Flash look order | each 14-tick flash starts with the alternate look | D-037 |
| Exit path | sideways at the current bounce height, then up | D-035 |

Not implemented (MECHANICS 13): attract/demo mode, intermissions, coin/credit
screen, 2-player mode, cabinet settings, saving the high score to disk.

Presentation is original by design (D-003, D-004, CLAUDE.md hard rule 4):
the repository ships no art, font or sound; tests use a synthetic theme drawn in
code, and themes are built locally by the user with `tools/make_theme.py` (D-064).

## 5 Detail: tests per section

#### 0
- `tests/config/test_constants.py` (module-level citation)
- `tests/core/test_direction.py`: `test_direction`
- `tests/core/test_geometry.py`: `test_tile_center`
- `tests/core/test_timer.py`: `test_seconds_to_ticks`
- `tests/domain/actors/test_actor.py`: `test_reset_restores_position_direction_and_fraction`, `test_tick_accumulates_fractional_pixels`, `test_turn_at_tile_center`
- `tests/domain/test_maze.py`: `test_classic_hud_rows_are_walls`, `test_classic_pellets`, `test_custom_maze_uses_screen_coordinates_and_preserves_spaces`, `test_unknown_symbol_reports_screen_row_and_column`

#### 1.1
- `tests/domain/test_maze.py`: `test_classic_hud_rows_are_walls`, `test_classic_pellets`, `test_custom_maze_uses_screen_coordinates_and_preserves_spaces`, `test_unknown_symbol_reports_screen_row_and_column`
- `tests/domain/test_pellets.py`: `test_classic_field_starts_full`, `test_eating_returns_kind_and_updates_remaining_pellets`, `test_reset_restores_initial_pellets`
- `tests/domain/test_world.py`: `test_player_can_clear_every_pellet_of_the_classic_maze`

- `tests/domain/test_maze_data.py` (no citation): `test_dimensions`, `test_only_known_symbols`, `test_pellet_counts`, `test_house_door_and_tunnel`, `test_every_pellet_reachable_from_player_start`

#### 1.2
- `tests/config/test_constants.py`: `test_centered_positions_sit_between_tiles_13_and_14`, `test_key_locations_are_on_their_tiles`
- `tests/domain/actors/ghosts/test_personalities.py`: `test_create_ghosts_builds_the_four_personalities_at_their_starts`
- `tests/domain/actors/ghosts/test_states.py`: `test_chaser_starts_roaming_and_the_others_wait_in_their_slots`
- `tests/domain/test_game_flow.py` (module-level citation)
- `tests/domain/test_maze.py`: `test_closed_door_and_house`
- `tests/domain/test_world.py`: `test_empty_start_tiles_emit_no_events`, `test_world_starts_the_ghosts_at_their_start_poses_in_personality_order`
- `tests/domain/test_world_bonus.py` (module-level citation)
- `tests/domain/test_world_flow.py` (module-level citation)
- `tests/rendering/test_actor_views.py` (module-level citation)

#### 1.3
- `tests/config/test_constants.py`: `test_tunnel_wrap_covers_hidden_tiles`
- `tests/domain/actors/ghosts/test_ghost.py`: `test_no_up_tile_blocks_the_upward_turn`
- `tests/domain/actors/ghosts/test_navigation.py`: `test_neighbor_wraps_through_the_tunnel`, `test_tunnel_edge_stays_passable_through_the_wrap`
- `tests/domain/actors/ghosts/test_states.py`: `test_eyes_plan_ignores_no_up_tiles`
- `tests/domain/actors/test_actor.py`: `test_horizontal_step_on_another_row_does_not_wrap`, `test_tick_wraps_in_both_directions`
- `tests/domain/actors/test_player.py`: `test_player_is_not_slowed_on_tunnel_tiles`
- `tests/domain/test_maze.py`: `test_classic_no_up_tiles`, `test_tunnel_and_wrap`
- `tests/domain/test_world.py`: `test_player_can_be_steered_through_the_tunnel`

- `tests/domain/test_maze_data.py` (no citation): `test_no_up_tiles_are_open_corridor_with_open_tile_above`

#### 1.4
- `tests/domain/test_maze.py`: `test_closed_door_and_house`, `test_custom_maze_uses_screen_coordinates_and_preserves_spaces`

#### 2.1
- `tests/domain/test_world.py`: `test_a_roaming_ghost_catches_the_idle_player`, `test_fright_pauses_the_mode_timer_then_flashes_and_ends`, `test_world_starts_the_ghosts_at_their_start_poses_in_personality_order`

#### 2.2
- `tests/domain/test_game_flow.py`: `test_a_new_game_starts_with_the_long_ready_on_level_one`, `test_a_new_level_applies_every_reset`, `test_a_new_life_applies_every_reset`, `test_actors_appear_for_the_second_half_of_the_new_game_ready`, `test_death_runs_dying_then_the_short_ready_then_playing`, `test_dying_freezes_with_ghosts_visible_then_hides_them`, `test_eating_a_ghost_freezes_everything_and_hides_the_player`, `test_last_pellet_clears_the_level_then_level_two_starts`, `test_level_clear_freezes_then_flashes_the_maze`, `test_losing_the_last_life_ends_the_game`, `test_nothing_moves_during_ready`
- `tests/domain/test_world_flow.py`: `test_a_new_level_refills_the_pellets_and_applies_its_spec`, `test_a_new_life_keeps_the_pellets_and_resets_the_actors`, `test_eating_the_last_pellet_ends_the_tick`
- `tests/rendering/test_actor_views.py`: `test_player_view_plays_the_death_clip_while_dying_and_restarts_it`
- `tests/rendering/test_maze_view.py`: `test_maze_view_draws_wall_edges_and_door_with_four_flashes`
- `tests/scenes/test_play_scene.py`: `test_actors_appear_for_the_second_half_of_the_new_game_ready`, `test_death_animation_changes_the_player_image_after_the_freeze`

- `tests/rendering/test_hud_view.py` (no citation): `test_ready_text_is_drawn_on_row_20`, `test_game_over_text_is_drawn_on_row_20`, `test_ghost_points_are_drawn_at_the_eaten_ghost_during_ghost_eaten`
- `tests/scenes/test_title_scene.py` (no citation): `test_game_over_calls_on_exit_and_title_shows_high_score` (GAME_OVER, then title)

#### 2.3
- `tests/domain/test_game_flow.py`: `test_the_level_counter_keeps_counting`
- `tests/domain/test_levels.py`: `test_levels_21_and_up_share_the_last_row`
- `tests/domain/test_world_flow.py`: `test_levels_past_twenty_one_use_the_last_row`

#### 3
- `tests/domain/test_levels.py` (module-level citation)
- `tests/domain/test_world_flow.py`: `test_a_new_level_refills_the_pellets_and_applies_its_spec`

#### 3.1
- `tests/domain/actors/ghosts/test_elroy.py`: `test_elroy_2_speed_comes_from_the_level_spec`, `test_elroy_speed_on_open_tiles`, `test_elroy_stage_follows_the_level_thresholds`
- `tests/domain/test_fright.py`: `test_duration_and_flash_window_follow_the_level_table`
- `tests/domain/test_levels.py`: `test_every_level_row_matches_the_mechanics_table`, `test_level_rows`, `test_levels_21_and_up_share_the_last_row`, `test_levels_without_fright`
- `tests/domain/test_world.py` (module-level citation)

#### 3.2
- `tests/domain/test_bonus.py`: `test_eaten_when_the_player_is_on_tile_13_20`, `test_reset_starts_a_new_level_with_its_item`
- `tests/domain/test_enums.py`: `test_bonus_kinds_follow_tier_order`
- `tests/domain/test_levels.py`: `test_bonus_items`, `test_every_bonus_row_matches_the_mechanics_table`
- `tests/domain/test_world_bonus.py`: `test_eating_the_bonus_scores_its_points`

#### 4.1
- `tests/domain/actors/test_player.py`: `test_buffers_input_until_the_adjacent_tile_opens`, `test_latest_input_replaces_the_buffered_turn`, `test_reset_clears_the_pause_and_buffered_turn`
- `tests/domain/test_world.py`: `test_intent_direction_steers_the_player`

#### 4.2
- `tests/domain/actors/test_player.py`: `test_player_can_pass_the_outer_tunnel_centers`, `test_stops_at_tile_center_until_a_passable_turn_is_requested`
- `tests/rendering/test_actor_views.py`: `test_player_view_holds_its_frame_while_blocked`

#### 4.3
- `tests/domain/actors/test_player.py`: `test_reverses_even_when_no_whole_pixel_is_available`, `test_reverses_off_center_on_the_next_tick`

#### 4.4
- `tests/domain/actors/test_player.py`: `test_corner_aligns_from_both_entry_edges`, `test_corner_from_a_vertical_approach`

#### 4.5
- `tests/domain/actors/test_player.py`: `test_eating_pause_preserves_fractional_movement`, `test_reset_clears_the_pause_and_buffered_turn`
- `tests/domain/test_world.py`: `test_dot_starts_a_one_tick_eating_pause`, `test_energizer_scores_fifty_and_pauses_three_ticks`, `test_ghosts_keep_moving_during_the_eating_pause`, `test_player_can_clear_every_pellet_of_the_classic_maze`, `test_step_eats_a_dot_and_emits_pellet_eaten`

#### 4.6
- `tests/domain/actors/test_player.py`: `test_uses_the_current_level_speed`
- `tests/domain/test_world.py`: `test_the_player_runs_at_fright_speed_during_a_fright`

#### 5.1
- `tests/domain/actors/ghosts/test_ghost.py`: `test_plans_on_entering_the_previous_tile_and_turns_at_the_center`, `test_uses_the_new_target_for_the_next_plan`
- `tests/domain/actors/ghosts/test_states.py`: `test_ghost_facing_right_heads_right_after_the_exit`

#### 5.2
- `tests/domain/actors/ghosts/test_ghost.py`: `test_no_up_tile_blocks_the_upward_turn`, `test_same_junction_without_no_up_turns_up`
- `tests/domain/actors/ghosts/test_navigation.py`: `test_block_up_forbids_up_even_toward_an_up_target`, `test_never_picks_the_reverse_even_when_the_target_is_behind`, `test_picks_the_neighbour_closest_to_the_target`, `test_skips_blocked_neighbours`, `test_tie_between_down_and_right_prefers_down`, `test_ties_follow_up_left_down_right`

#### 5.3
- `tests/domain/actors/ghosts/test_ghost.py`: `test_never_reverses_on_its_own`
- `tests/domain/actors/ghosts/test_navigation.py`: `test_keeps_the_current_direction_when_nothing_qualifies`, `test_never_picks_the_reverse_even_when_the_target_is_behind`

#### 5.4
- `tests/domain/actors/ghosts/test_ghost.py`: `test_after_a_reversal_the_ghost_replans_with_the_reversed_direction`, `test_reset_clears_a_pending_reversal`, `test_reversal_waits_for_the_next_tile`
- `tests/domain/actors/ghosts/test_states.py`: `test_energizer_during_a_fright_does_not_reverse_a_frightened_ghost`, `test_energizer_reverses_a_roaming_ghost_and_frightens_it`, `test_mode_change_while_waiting_makes_the_ghost_exit_facing_right`, `test_roaming_ghost_reverses_on_a_mode_change`, `test_waiting_ghost_ignores_a_mode_change`
- `tests/domain/test_mode_controller.py`: `test_one_tick_scatter_on_levels_2_to_4`
- `tests/domain/test_world.py`: `test_energizer_frightens_every_ghost_and_reverses_those_outside`, `test_ghost_inside_during_a_mode_change_exits_facing_right`, `test_mode_change_is_emitted_and_reverses_every_ghost`

#### 5.5
- `tests/domain/actors/ghosts/test_elroy.py`: `test_elroy_2_speed_comes_from_the_level_spec`, `test_elroy_speed_on_open_tiles`, `test_tunnel_and_fright_speeds_come_before_elroy`
- `tests/domain/actors/ghosts/test_eyes.py`: `test_eyes_move_at_eyes_speed_all_the_way_into_the_house`
- `tests/domain/actors/ghosts/test_ghost.py`: `test_moves_at_the_level_ghost_speed`
- `tests/domain/actors/ghosts/test_states.py`: `test_eyes_speed_beats_every_other_rule`, `test_frightened_speed_and_tunnel_priority`, `test_house_speed_beats_tunnel_speed`, `test_house_speed_in_the_slot_and_normal_speed_after_the_exit`, `test_roaming_ghost_on_a_tunnel_tile_uses_tunnel_speed`, `test_roaming_ghost_uses_normal_speed`

#### 6.1
- `tests/config/test_constants.py`: `test_scatter_targets`
- `tests/domain/actors/ghosts/test_elroy.py`: `test_chaser_without_elroy_scatters`
- `tests/domain/actors/ghosts/test_personalities.py`: `test_scatter_target_values`, `test_scatter_targets`
- `tests/domain/test_world.py`: `test_scatter_targets_are_the_corner_tiles`

#### 6.2
- `tests/domain/actors/ghosts/test_personalities.py`: `test_chaser_targets_the_player_tile`
- `tests/domain/test_world.py`: `test_chase_targets_follow_the_player`

#### 6.3
- `tests/domain/actors/ghosts/test_personalities.py`: `test_ambusher_target_may_lie_off_screen`, `test_ambusher_targets_four_tiles_ahead`

#### 6.4
- `tests/domain/actors/ghosts/test_personalities.py`: `test_flanker_doubles_the_vector_from_chaser_to_pivot`, `test_flanker_ignores_its_own_tile`, `test_flanker_pivot_is_two_tiles_ahead`

#### 6.5
- `tests/domain/actors/ghosts/test_personalities.py`: `test_shy_boundary_63_versus_64`, `test_shy_chases_only_from_eight_tiles_or_more`

#### 6.6
- `tests/domain/actors/ghosts/test_elroy.py`: `test_chaser_in_elroy_chases_during_scatter`, `test_chaser_without_elroy_scatters`, `test_elroy_stage_follows_the_level_thresholds`, `test_only_the_chaser_has_elroy`, `test_resumed_elroy_follows_pellets_remaining_again`, `test_suspended_elroy_uses_normal_speed_and_scatter`
- `tests/domain/actors/ghosts/test_personalities.py`: `test_personalities_override_only_their_targets`
- `tests/domain/test_game_flow.py`: `test_a_new_level_applies_every_reset`, `test_a_new_life_applies_every_reset`
- `tests/domain/test_world.py`: `test_chaser_in_elroy_chases_during_scatter_in_the_world`, `test_suspended_elroy_resumes_when_the_shy_ghost_starts_leaving`

#### 7
- `tests/core/test_timer.py`: `test_expires_on_final_tick_and_stays_at_zero`, `test_paused_ticks_do_not_reduce_remaining_time`, `test_restart_resets_duration_and_pause_state`, `test_seconds_to_ticks`
- `tests/domain/test_game_flow.py`: `test_a_new_life_applies_every_reset`
- `tests/domain/test_levels.py`: `test_mode_schedule`
- `tests/domain/test_mode_controller.py`: `test_level_1_switch_points`, `test_level_5_schedule`, `test_one_tick_scatter_on_levels_2_to_4`, `test_pausing_shifts_switch_points`, `test_restart_resets_schedule_and_pause`
- `tests/domain/test_world.py`: `test_fright_pauses_the_mode_timer_then_flashes_and_ends`, `test_frightened_ghosts_wander_reproducibly_with_the_seeded_rng`, `test_mode_change_is_emitted_and_reverses_every_ghost`

#### 8.1
- `tests/domain/actors/ghosts/test_eyes.py`: `test_revived_ghost_is_not_frightened_even_after_an_energizer_on_the_way`
- `tests/domain/actors/ghosts/test_states.py`: `test_energizer_during_a_fright_does_not_reverse_a_frightened_ghost`, `test_energizer_leaves_eyes_unaffected`, `test_energizer_reverses_a_roaming_ghost_and_frightens_it`, `test_energizer_without_fright_only_reverses`, `test_ghost_released_during_a_fright_leaves_frightened`, `test_waiting_ghost_turns_frightened_but_stays_inside`
- `tests/domain/test_fright.py`: `test_a_level_without_fright_never_starts_one`, `test_an_energizer_during_a_fright_restarts_it_with_the_full_duration`, `test_start_runs_the_level_fright_time`
- `tests/domain/test_world.py`: `test_energizer_frightens_every_ghost_and_reverses_those_outside`, `test_energizer_on_a_level_without_fright_only_reverses`, `test_second_energizer_restarts_the_fright`
- `tests/rendering/test_actor_views.py`: `test_ghost_view_shows_the_frightened_clip_during_a_fright`

#### 8.2
- `tests/core/test_rng.py`: `test_reseed_replays_sequence_without_sharing_state`
- `tests/domain/actors/ghosts/test_navigation.py`: `test_random_choice_draws_once_per_decision_from_the_seeded_rng`, `test_random_choice_ignores_no_up_tiles`, `test_random_choice_skips_blocked_directions_clockwise`, `test_random_choice_starts_at_the_drawn_clockwise_direction`, `test_random_choice_wraps_from_left_to_up`
- `tests/domain/actors/ghosts/test_states.py`: `test_frightened_ghost_never_turns_back_on_its_own`, `test_frightened_plan_ignores_no_up_tiles`, `test_frightened_wandering_is_reproducible_with_a_seeded_rng`
- `tests/domain/test_game_flow.py`: `test_a_new_level_applies_every_reset`, `test_a_new_life_applies_every_reset`
- `tests/domain/test_replay.py` (module-level citation)
- `tests/domain/test_world.py`: `test_frightened_ghosts_wander_reproducibly_with_the_seeded_rng`, `test_world_reseeds_the_rng_at_the_start_of_the_level`

#### 8.3
- `tests/domain/actors/ghosts/test_states.py`: `test_fright_end_returns_to_scatter_chase_without_reversing`, `test_fright_end_while_inside_restores_the_normal_look`
- `tests/domain/test_fright.py`: `test_duration_and_flash_window_follow_the_level_table`, `test_each_flash_shows_seven_alternate_then_seven_normal_ticks`, `test_fright_flashes_for_the_last_flashes_times_14_ticks_and_then_ends`, `test_is_flashing_only_inside_the_window`, `test_start_runs_the_level_fright_time`
- `tests/domain/test_world.py`: `test_fright_pauses_the_mode_timer_then_flashes_and_ends`, `test_ghosts_return_to_scatter_chase_when_the_fright_ends`
- `tests/rendering/test_actor_views.py`: `test_ghost_view_alternates_flashing_and_frightened_looks`, `test_ghost_view_returns_to_the_move_clip_after_the_fright`

#### 8.4
- `tests/domain/actors/ghosts/test_eyes.py`: `test_eating_a_frightened_ghost_turns_it_into_eyes`, `test_only_a_frightened_ghost_can_be_eaten`
- `tests/domain/test_collision.py`: `test_combo_doubles_per_ghost_and_restarts_per_energizer`, `test_invincible_player_still_eats_frightened_ghosts`, `test_two_frightened_ghosts_on_one_tile_are_both_eaten_in_order`
- `tests/domain/test_game_flow.py`: `test_eating_a_ghost_freezes_everything_and_hides_the_player`
- `tests/domain/test_scoring.py`: `test_ghost_combo_across_two_energizers`
- `tests/domain/test_world.py`: `test_eaten_ghost_points_are_added_to_the_score`, `test_the_player_eats_a_frightened_ghost_that_reaches_him`

#### 9.1
- `tests/domain/actors/ghosts/test_eyes.py`: `test_eating_a_frightened_ghost_turns_it_into_eyes`, `test_eyes_eaten_on_the_entry_go_straight_down`, `test_eyes_reach_their_slot_from_far_tiles_and_revive`, `test_eyes_turn_down_exactly_at_the_entry_point`, `test_factory_gives_every_ghost_its_own_slot`, `test_ghost_shows_as_eyes_until_it_revives`, `test_revived_ghost_is_not_frightened_even_after_an_energizer_on_the_way`
- `tests/domain/actors/ghosts/test_states.py`: `test_eyes_plan_ignores_no_up_tiles`, `test_eyes_target_the_house_exit_tile`, `test_state_flags`
- `tests/domain/test_ghost_house.py`: `test_bug_fix_keeps_a_revived_ghost_from_being_trapped`, `test_revived_chaser_is_released_at_once`, `test_revived_ghost_waits_for_the_global_counter_while_it_runs`
- `tests/domain/test_world.py`: `test_eaten_ghosts_revive_and_the_house_lets_them_out_at_once`
- `tests/rendering/test_actor_views.py`: `test_ghost_view_shows_the_eyes_clip_for_an_eaten_ghost`

#### 9.2
- `tests/domain/actors/ghosts/test_states.py`: `test_waiting_ghost_bounces_around_the_slot_row`
- `tests/domain/test_world.py`: `test_ghosts_move_every_tick_of_play`

#### 9.3
- `tests/domain/test_ghost_house.py`: `test_fresh_house_releases_ghosts_at_limit_zero_on_the_first_tick`, `test_ghost_at_its_limit_leaves_when_the_global_counter_switches_off`, `test_idle_release_passes_the_active_counter_to_the_next_ghost`, `test_level_1_releases_flanker_at_30_then_shy_60_pellets_later`, `test_level_2_releases_shy_at_50`, `test_only_the_preferred_ghost_counts_pellets`, `test_personal_counters_are_paused_and_kept_on_life_lost`, `test_restart_level_releases_ghosts_whose_limit_is_zero`, `test_restart_level_resets_counters_and_switches_global_counter_off`
- `tests/domain/test_levels.py`: `test_house_dot_limits`
- `tests/domain/test_world.py`: `test_house_releases_ambusher_at_once_and_the_rest_by_the_idle_timer`, `test_steady_eating_releases_flanker_and_shy_by_their_personal_counters`, `test_suspended_elroy_resumes_when_the_shy_ghost_starts_leaving`

#### 9.4
- `tests/domain/test_game_flow.py`: `test_a_new_life_applies_every_reset`, `test_after_a_death_the_global_counter_holds_the_ambusher`
- `tests/domain/test_ghost_house.py`: `test_global_counter_skips_ghosts_that_already_left`, `test_life_lost_returns_ghosts_and_starts_global_counter`, `test_personal_counters_resume_after_the_global_counter_switches_off`, `test_revived_ghost_waits_for_the_global_counter_while_it_runs`
- `tests/domain/test_levels.py`: `test_global_release_values`

#### 9.5
- `tests/domain/test_ghost_house.py`: `test_idle_release_passes_the_active_counter_to_the_next_ghost`, `test_idle_timer_releases_preferred_ghost_and_restarts`, `test_life_lost_keeps_the_idle_timer_running`
- `tests/domain/test_levels.py`: `test_house_idle_limit`
- `tests/domain/test_world.py`: `test_world_starts_the_ghosts_at_their_start_poses_in_personality_order`

#### 9.6
- `tests/domain/actors/ghosts/test_eyes.py`: `test_mode_change_while_entering_counts_as_inside`
- `tests/domain/actors/ghosts/test_states.py`: `test_center_ghost_goes_straight_up`, `test_energizer_inside_is_not_a_mode_change`, `test_ghost_facing_right_heads_right_after_the_exit`, `test_ghost_released_during_a_fright_leaves_frightened`, `test_mode_change_while_leaving_makes_the_ghost_exit_facing_right`, `test_mode_change_while_waiting_makes_the_ghost_exit_facing_right`, `test_release_moves_sideways_then_up_and_roams_facing_left`, `test_release_of_a_roaming_ghost_changes_nothing`, `test_right_slot_ghost_moves_left_to_the_center_line`
- `tests/domain/test_world.py`: `test_ghost_inside_during_a_mode_change_exits_facing_right`, `test_released_ghost_leaves_the_house_and_roams`

#### 10
- `tests/domain/test_collision.py`: `test_a_lethal_ghost_stops_the_resolution`, `test_eyes_and_house_ghosts_pass_through`, `test_head_on_swap_kills_the_player`, `test_invincible_player_still_eats_frightened_ghosts`, `test_invincible_player_survives_a_lethal_touch`, `test_roaming_ghost_on_the_player_tile_kills_him`, `test_same_tile_touches`, `test_swapping_tiles_touches`, `test_two_frightened_ghosts_on_one_tile_are_both_eaten_in_order`
- `tests/domain/test_world.py`: `test_a_roaming_ghost_catches_the_idle_player`, `test_ghosts_return_to_scatter_chase_when_the_fright_ends`, `test_the_player_eats_a_frightened_ghost_that_reaches_him`
- `tests/domain/test_world_flow.py`: `test_a_caught_player_is_reported_for_that_tick_only`

#### 11
- `tests/config/test_constants.py`: `test_scoring_values`

#### 11.1
- `tests/domain/test_pellets.py`: `test_eating_returns_kind_and_updates_remaining_pellets`
- `tests/domain/test_scoring.py`: `test_points_for_dots_energizers_ghosts_and_bonus_items`
- `tests/domain/test_world.py`: `test_eaten_ghost_points_are_added_to_the_score`, `test_energizer_scores_fifty_and_pauses_three_ticks`, `test_player_can_clear_every_pellet_of_the_classic_maze`, `test_score_keeps_running_over_several_pellets`, `test_step_eats_a_dot_and_emits_pellet_eaten`

#### 11.2
- `tests/domain/test_game_flow.py`: `test_a_new_game_after_game_over_keeps_the_high_score`
- `tests/domain/test_scoring.py`: `test_a_new_game_awards_the_extra_life_again`, `test_a_new_game_starts_with_three_lives_and_no_score`, `test_losing_lives_counts_down_to_zero`, `test_the_extra_life_is_awarded_once_when_the_score_reaches_10000`, `test_the_extra_life_is_not_awarded_again_after_losing_lives`, `test_the_high_score_follows_the_score_and_survives_a_new_game`
- `tests/domain/test_world.py`: `test_the_world_reports_the_extra_life_once`

#### 11.3
- `tests/domain/test_bonus.py`: `test_eaten_points_are_shown_for_120_ticks`, `test_eaten_when_the_player_is_on_tile_13_20`, `test_lifetime_is_540_plus_randrange_60`, `test_remove_clears_the_bonus_without_an_event`, `test_spawns_at_70_and_170_pellets_eaten`
- `tests/domain/test_game_flow.py`: `test_a_new_level_applies_every_reset`, `test_a_new_life_applies_every_reset`, `test_an_active_bonus_disappears_when_the_level_ends`, `test_an_active_bonus_disappears_when_the_player_dies`
- `tests/domain/test_world_bonus.py`: `test_bonus_spawns_on_the_seventieth_pellet`, `test_eating_the_bonus_scores_its_points`, `test_same_seed_gives_the_same_lifetime`
- `tests/rendering/test_bonus_view.py`: `test_active_item_is_drawn_anchored_on_its_position`, `test_eaten_item_shows_its_points_on_its_row`

- `tests/rendering/test_hud_view.py` (no citation): `test_level_one_shows_a_single_icon_at_the_bottom_right`, `test_only_the_last_seven_levels_show_icons`

#### 12
- `tests/domain/actors/ghosts/test_personalities.py`: `test_ambusher_targets_four_tiles_ahead`, `test_flanker_pivot_is_two_tiles_ahead`
- `tests/domain/test_collision.py`: `test_head_on_swap_kills_the_player`, `test_swapping_tiles_touches`
- `tests/domain/test_game_flow.py`: `test_the_level_counter_keeps_counting`
- `tests/domain/test_ghost_house.py`: `test_bug_fix_keeps_a_revived_ghost_from_being_trapped`, `test_global_counter_switches_off_at_32_even_if_shy_left_before`

#### 14
- `tests/config/test_constants.py`: `test_section_14_matches_the_constants`
