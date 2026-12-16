"""Rebuild the gameplay evidence from the supplied C, PE, scripts and PAKs without running the client."""

import argparse

import abilities
import advancement
import alley_aim
import alley_board
import alley_catalog
import alley_clock
import alley_cover
import alley_entry
import alley_finish
import alley_follow
import alley_guard
import alley_launch
import alley_link
import alley_lob
import alley_probe
import alley_rate
import alley_score
import alley_sound
import alley_window
import appearances
import assist_aim
import assist_ball
import assist_board
import assist_clock
import assist_extra
import assist_kind
import assist_pass
import assist_paths
import assist_records
import assist_series
import assist_shot
import assist_sides
import assist_turn
import bag_flags
import balances
import ball
import block_adjust
import block_apply
import block_ball
import block_clips
import block_contact
import block_draw
import block_drive
import block_example
import block_host
import block_next
import block_notices
import block_predict
import block_prior
import block_race
import block_range
import block_records
import block_relay
import block_render
import block_retry
import block_route
import block_second
import block_start
import block_vector
import board_apply
import board_chain
import board_clips
import board_context
import board_direction
import board_example
import board_finish
import board_follow
import board_gate
import board_host
import board_input
import board_live
import board_origin
import board_predict
import board_reach
import board_records
import board_relay
import board_release
import board_render
import board_return
import board_second
import board_shape
import board_style
import board_touch
import bonuses
import channels
import clock_hud
import clocks
import costume_sound
import costumes
import court_events
import court_queue
import creation_cards
import creation_forms
import creation_gates
import creation_hair
import creation_list
import creation_menu
import creation_normal
import creation_options
import creation_pc
import creation_preview
import creation_results
import creation_roster
import creation_slots
import deny_catch
import deny_clock
import deny_draw
import deny_entry
import deny_game
import deny_gate
import deny_keys
import deny_meter
import deny_race
import deny_reply
import deny_score
import deny_second
import deny_steps
import deny_vector
import dispatch
import gauge_atlas
import gauge_clock
import gauge_cues
import gauge_events
import gauge_hud
import gauge_meter
import gauge_order
import gauge_points
import gauge_rate
import gauge_relay
import gauge_series
import gauge_sound
import gauge_source
import gauge_space
import gauge_start
import gauge_tags
import growth
import inventory
import jumper_attempt
import jumper_ball
import jumper_curve
import jumper_draw
import jumper_edges
import jumper_example
import jumper_expiry
import jumper_flight
import jumper_notices
import jumper_order
import jumper_origin
import jumper_play
import jumper_pool
import jumper_relay
import jumper_release
import jumper_route
import jumper_score
import jumper_shared
import jumper_side
import jumper_sounds
import jumper_view
import layers
import legacy_court
import legacy_layout
import lobby_actions
import lobby_channels
import lobby_choice
import lobby_entry
import lobby_lists
import lobby_pages
import lobby_panel
import lobby_queries
import lobby_quick
import lobby_replies
import lobby_rows
import lobby_selection
import lobby_shortcut
import lobby_tabs
import lobby_updates
import motion_codes
import npc
import opening_after
import opening_angle
import opening_cast
import opening_control
import opening_formation
import opening_full
import opening_half
import opening_host
import opening_hud
import opening_pairs
import opening_player
import opening_popup
import opening_reach
import opening_render
import opening_reset
import opening_rest
import opening_return
import opening_roster
import opening_scenes
import opening_selection
import opening_spots
import opening_start
import opening_tip
import opening_toss
import opening_touch
import opening_vectors
import opening_wait
import passing_adjust
import passing_dribble
import passing_events
import passing_example
import passing_filter
import passing_finish
import passing_flight
import passing_hud
import passing_inputs
import passing_intercept
import passing_keys
import passing_launch
import passing_long
import passing_loose
import passing_marks
import passing_matrix
import passing_notices
import passing_outcomes
import passing_playback
import passing_precision
import passing_queue
import passing_ranges
import passing_receiver
import passing_records
import passing_relay
import passing_selection
import passing_sender
import passing_short
import passing_signal
import passing_skills
import passing_special
import passing_support
import passing_timing
import passing_weights
import periods
import pick_apply
import pick_award
import pick_box
import pick_chain
import pick_clips
import pick_dive
import pick_events
import pick_example
import pick_finish
import pick_flight
import pick_gates
import pick_ground
import pick_held
import pick_history
import pick_host
import pick_normal
import pick_notices
import pick_pass
import pick_pop
import pick_quick
import pick_receive
import pick_relay
import pick_render
import pick_request
import pick_sample
import pick_space
import pick_targets
import pick_view
import play_modes
import play_totals
import play_writes
import playdata
import previews
import purchases
import restarts
import result_ui
import results
import retry_award
import retry_ball
import retry_cache
import retry_claim
import retry_clock
import retry_due
import retry_gate
import retry_host
import retry_notices
import retry_play
import retry_reach
import retry_score
import retry_select
import retry_sounds
import retry_view
import room_actions
import room_buttons
import room_chief
import room_complete
import room_counter
import room_dropdown
import room_entry
import room_gates
import room_handoff
import room_layers
import room_loading
import room_members
import room_options
import room_panel
import room_practice
import room_progress
import room_ready
import room_replies
import room_roster
import room_settings
import room_slots
import room_transition
import room_wait
import scoring
import shot_inputs
import skill_bag
import skill_flags
import solutions
import steal_adjust
import steal_apply
import steal_calls
import steal_clips
import steal_clock
import steal_counter
import steal_draw
import steal_drop
import steal_effects
import steal_event
import steal_example
import steal_finish
import steal_history
import steal_host
import steal_keys
import steal_modes
import steal_notices
import steal_odds
import steal_pass
import steal_pop
import steal_relay
import steal_sounds
import steal_space
import steal_targets
import steal_track
import steal_view
import steal_zone
import step_apply
import step_bounce
import step_bounds
import step_clips
import step_contact
import step_dash
import step_dispatch
import step_drop
import step_energy
import step_example
import step_frame
import step_heading
import step_keys
import step_meter
import step_odds
import step_rate
import step_receive
import step_relay
import step_render
import step_result
import step_spatial
import step_speed
import step_start
import step_tick
import step_turn
import timelines
import uniforms
import wardrobe
import wear_lists
from assets import Scan, load_packs
from catalog import item_index
from client import Client, exports


def table_schemas(*reports):
    """Keep registration order, but never silently overwrite an earlier report's TSV."""
    tables = {}
    for report in reports:
        for name, columns in report.TABLES.items():
            if name in tables:
                raise ValueError(f'Duplicate table: {name}')
            tables[name] = columns
    return tables


TABLES = table_schemas(
    abilities,
    skill_flags,
    npc,
    bonuses,
    timelines,
    previews,
    shot_inputs,
    solutions,
    court_events,
    court_queue,
    ball,
    scoring,
    clocks,
    clock_hud,
    restarts,
    periods,
    results,
    result_ui,
    growth,
    advancement,
    balances,
    purchases,
    inventory,
    skill_bag,
    wear_lists,
    costumes,
    channels,
    wardrobe,
    layers,
    uniforms,
    appearances,
    costume_sound,
    creation_roster,
    creation_gates,
    creation_menu,
    creation_normal,
    creation_list,
    creation_cards,
    creation_options,
    creation_forms,
    creation_results,
    creation_pc,
    creation_preview,
    creation_slots,
    creation_hair,
    lobby_entry,
    lobby_channels,
    lobby_tabs,
    lobby_choice,
    lobby_replies,
    lobby_lists,
    lobby_updates,
    lobby_panel,
    lobby_rows,
    lobby_queries,
    lobby_pages,
    lobby_actions,
    lobby_selection,
    lobby_quick,
    lobby_shortcut,
    room_entry,
    room_settings,
    room_roster,
    room_members,
    room_slots,
    room_panel,
    room_dropdown,
    room_chief,
    room_wait,
    room_buttons,
    room_gates,
    room_ready,
    room_actions,
    room_options,
    room_practice,
    room_counter,
    room_replies,
    room_loading,
    room_progress,
    room_complete,
    room_handoff,
    room_layers,
    room_transition,
    opening_scenes,
    opening_cast,
    opening_selection,
    opening_player,
    opening_hud,
    opening_roster,
    opening_pairs,
    opening_vectors,
    opening_formation,
    opening_wait,
    opening_host,
    opening_rest,
    opening_popup,
    opening_start,
    opening_after,
    opening_toss,
    opening_reach,
    opening_angle,
    opening_tip,
    opening_touch,
    opening_control,
    opening_reset,
    opening_full,
    opening_half,
    opening_spots,
    opening_return,
    opening_render,
    passing_keys,
    passing_marks,
    passing_inputs,
    passing_selection,
    passing_ranges,
    passing_skills,
    passing_intercept,
    passing_weights,
    passing_flight,
    passing_outcomes,
    passing_launch,
    passing_short,
    passing_long,
    passing_timing,
    passing_example,
    passing_matrix,
    passing_signal,
    passing_special,
    passing_adjust,
    passing_sender,
    passing_receiver,
    passing_events,
    passing_loose,
    passing_hud,
    passing_relay,
    passing_precision,
    passing_queue,
    passing_filter,
    passing_records,
    passing_finish,
    passing_support,
    passing_dribble,
    passing_playback,
    passing_notices,
    step_frame,
    step_keys,
    step_dispatch,
    step_heading,
    step_start,
    step_apply,
    step_turn,
    step_rate,
    step_render,
    step_clips,
    step_bounce,
    step_spatial,
    step_tick,
    step_meter,
    step_energy,
    step_dash,
    step_speed,
    step_bounds,
    step_contact,
    step_odds,
    step_result,
    step_drop,
    step_relay,
    step_receive,
    step_example,
    pick_space,
    pick_flight,
    pick_ground,
    pick_gates,
    pick_box,
    pick_normal,
    pick_held,
    pick_dive,
    pick_request,
    pick_relay,
    pick_host,
    pick_receive,
    pick_pop,
    pick_apply,
    pick_award,
    pick_render,
    pick_history,
    pick_view,
    pick_clips,
    pick_sample,
    pick_events,
    pick_notices,
    pick_quick,
    pick_targets,
    pick_finish,
    pick_pass,
    pick_chain,
    pick_example,
    steal_keys,
    steal_clock,
    steal_targets,
    steal_space,
    steal_modes,
    steal_adjust,
    steal_zone,
    steal_odds,
    steal_draw,
    steal_calls,
    steal_relay,
    steal_host,
    steal_pop,
    steal_apply,
    steal_effects,
    steal_event,
    steal_drop,
    steal_history,
    steal_clips,
    steal_track,
    steal_notices,
    steal_view,
    steal_sounds,
    steal_finish,
    steal_counter,
    steal_pass,
    steal_example,
    jumper_attempt,
    jumper_draw,
    jumper_route,
    jumper_play,
    jumper_origin,
    jumper_pool,
    jumper_relay,
    jumper_notices,
    jumper_release,
    jumper_expiry,
    jumper_score,
    jumper_curve,
    jumper_ball,
    jumper_edges,
    jumper_sounds,
    jumper_shared,
    jumper_view,
    jumper_order,
    jumper_flight,
    jumper_side,
    jumper_example,
    board_clips,
    board_input,
    board_gate,
    board_context,
    board_reach,
    board_direction,
    board_predict,
    board_style,
    board_host,
    board_relay,
    board_apply,
    board_shape,
    board_touch,
    board_render,
    board_second,
    board_finish,
    board_origin,
    board_follow,
    board_return,
    board_release,
    board_live,
    board_example,
    board_chain,
    block_route,
    block_clips,
    block_prior,
    block_range,
    block_start,
    block_draw,
    block_adjust,
    block_predict,
    block_vector,
    block_host,
    block_relay,
    block_apply,
    block_second,
    block_notices,
    block_render,
    block_ball,
    block_example,
    block_race,
    block_next,
    block_drive,
    block_contact,
    block_retry,
    retry_play,
    retry_select,
    retry_notices,
    retry_clock,
    retry_cache,
    retry_due,
    retry_host,
    retry_score,
    retry_view,
    retry_ball,
    retry_sounds,
    retry_gate,
    retry_reach,
    retry_claim,
    retry_award,
    legacy_court,
    legacy_layout,
    playdata,
    play_modes,
    play_totals,
    play_writes,
    block_records,
    board_records,
    assist_ball,
    assist_kind,
    assist_records,
    assist_paths,
    assist_extra,
    assist_pass,
    assist_shot,
    assist_turn,
    assist_clock,
    assist_aim,
    assist_series,
    assist_sides,
    assist_board,
    gauge_start,
    gauge_source,
    gauge_meter,
    gauge_events,
    gauge_space,
    gauge_relay,
    gauge_clock,
    gauge_rate,
    gauge_cues,
    gauge_sound,
    gauge_points,
    gauge_order,
    gauge_series,
    gauge_atlas,
    gauge_tags,
    gauge_hud,
    alley_catalog,
    alley_entry,
    alley_guard,
    alley_launch,
    alley_link,
    alley_window,
    alley_finish,
    alley_cover,
    alley_rate,
    alley_aim,
    alley_clock,
    alley_score,
    alley_lob,
    alley_board,
    alley_follow,
    alley_sound,
    deny_entry,
    deny_keys,
    deny_gate,
    deny_clock,
    deny_draw,
    deny_vector,
    deny_meter,
    deny_steps,
    deny_reply,
    deny_game,
    deny_race,
    deny_score,
    deny_second,
    deny_catch,
)


def run(check=False, export=False):
    c = Client()
    tags = abilities.stat_tags(c)
    motions = motion_codes.selectors(c, motion_codes.MOTION)
    selection = motion_codes.selectors(c, motion_codes.PREVIEW)
    events = motion_codes.event_calls(c)
    sc = Scan(lambda *_: None, gameplay=True)
    load_packs(sc)
    sc.files(c.lines)  # fresh loose-file audio index and original C literal pairs for costume_sound
    item_index(sc)  # selected_items for the NPC code check; no cached catalog expected
    idx = timelines.Index(sc)
    shop = previews.skill_shop(sc)
    with exports(export, TABLES) as record:
        reads = abilities.player_reads(c, record)
        abilities.report(c, sc, tags, reads, record, check)
        decoded = skill_flags.report(c, shop, selection, reads, record, check)
        npc.report(c, sc, tags, decoded, record, check)
        bonuses.report(c, sc, record, check)
        timelines.report(c, idx, motions, selection, events, record, check)
        previews.report(c, sc, idx, selection, shop, record, check)
        shot_inputs.report(c, tags, reads, record, check)
        solutions.report(c, sc, record, check)
        rx, tx = court_queue.peer_index(c)
        exceptions = court_queue.report(c, rx, tx, record, check)
        court_events.report(c, idx, motions, events, exceptions, sc.origins, record, check)
        ball.report(c, record, check)
        scoring.report(c, sc, rx, tx, record, check)
        clocks.report(c, record, check)
        clock_hud.report(c, sc, rx, record, check)
        restarts.report(c, motions, rx, tx, record, check)
        periods.report(c, record, check)
        layouts = results.report(c, record, check)
        result_ui.report(c, sc, rx, layouts, record, check)
        growth.report(c, sc, tags, record, check)
        advancement.report(c, sc, layouts, record, check)
        # Keep primary dispatch, local UI commands, and court traffic separate.
        routes, _ = dispatch.routes(c)
        balances.report(c, sc, routes, record, check)
        purchases.report(c, sc, routes, record, check)
        inventory.report(c, sc, routes, record, check)
        pivot = bag_flags.pivot_example(c, idx, motions, selection, events)
        skill_bag.report(c, sc, routes, shop, decoded, pivot, record, check)
        wear_lists.report(c, routes, record, check)
        costumes.report(c, sc, record, check)
        channels.report(c, sc, record, check)
        items, raw = wardrobe.report(c, sc, record, check)
        layers.report(c, sc, items, raw, record, check)
        uniforms.report(c, sc, record, check)
        appearances.report(c, sc, items, raw, record, check)
        costume_sound.report(c, sc, idx, items, record, check)
        # Selection, controls, local callbacks and projected assets are independent witnesses.
        creation_roster.report(c, sc, routes, idx, items, raw, record, check)
        creation_gates.report(c, sc, routes, record, check)
        creation_menu.report(c, sc, record, check)
        creation_normal.report(c, sc, record, check)
        creation_list.report(c, sc, record, check)
        creation_cards.report(c, sc, record, check)
        creation_options.report(c, sc, record, check)
        creation_forms.report(c, sc, record, check)
        creation_results.report(c, sc, routes, record, check)
        creation_pc.report(c, sc, routes, record, check)
        creation_preview.report(c, sc, idx, items, record, check)
        creation_slots.report(c, sc, record, check)
        creation_hair.report(c, sc, items, raw, record, check)
        # Channel pages and the three lobby lists, from the selection keys to each UI action.
        lobby_entry.report(c, sc, routes, record, check)
        lobby_channels.report(c, sc, routes, record, check)
        lobby_tabs.report(c, sc, record, check)
        lobby_choice.report(c, sc, routes, record, check)
        lobby_replies.report(c, sc, routes, record, check)
        lobby_lists.report(c, sc, routes, record, check)
        lobby_updates.report(c, sc, record, check)
        lobby_panel.report(c, sc, record, check)
        lobby_rows.report(c, sc, record, check)
        lobby_queries.report(c, sc, record, check)
        lobby_pages.report(c, sc, routes, record, check)
        lobby_actions.report(c, sc, routes, record, check)
        lobby_selection.report(c, sc, routes, record, check)
        lobby_quick.report(c, sc, routes, record, check)
        lobby_shortcut.report(c, sc, routes, record, check)
        # Room and Loading: separate roster/view state, UI commands and actual send sites.
        room_entry.report(c, sc, routes, record, check)
        room_settings.report(c, sc, routes, record, check)
        room_roster.report(c, sc, routes, record, check)
        room_members.report(c, sc, record, check)
        room_slots.report(c, sc, record, check)
        room_panel.report(c, sc, routes, record, check)
        room_dropdown.report(c, sc, record, check)
        room_chief.report(c, sc, routes, record, check)
        room_wait.report(c, sc, routes, record, check)
        room_buttons.report(c, sc, record, check)
        room_gates.report(c, sc, record, check)
        room_ready.report(c, sc, routes, record, check)
        room_actions.report(c, sc, record, check)
        room_options.report(c, sc, routes, record, check)
        room_practice.report(c, sc, routes, record, check)
        room_counter.report(c, sc, routes, record, check)
        room_replies.report(c, sc, routes, record, check)
        room_loading.report(c, sc, routes, record, check)
        room_progress.report(c, sc, routes, record, check)
        room_complete.report(c, sc, record, check)
        room_handoff.report(c, sc, record, check)
        room_layers.report(c, sc, record, check)
        room_transition.report(c, sc, routes, record, check)
        # Opening: local scenes, Host timing, tip events and the two restart layouts.
        scenes = opening_scenes.report(c, sc, record, check)
        opening_cast.report(c, sc, idx, scenes, record, check)
        opening_selection.report(c, scenes, routes, record, check)
        opening_player.report(c, scenes, record, check)
        opening_hud.report(c, sc, record, check)
        opening_roster.report(c, record, check)
        opening_pairs.report(c, routes, rx, tx, record, check)
        opening_vectors.report(c, rx, tx, record, check)
        opening_formation.report(c, record, check)
        opening_wait.report(c, rx, tx, record, check)
        opening_host.report(c, scenes, record, check)
        opening_rest.report(c, sc, routes, rx, tx, record, check)
        opening_popup.report(c, sc, record, check)
        opening_start.report(c, sc, rx, tx, record, check)
        opening_after.report(c, record, check)
        opening_toss.report(c, record, check)
        opening_reach.report(c, record, check)
        opening_angle.report(c, record, check)
        opening_tip.report(c, idx, motions, record, check)
        opening_touch.report(c, idx, motions, rx, tx, record, check)
        opening_control.report(c, rx, tx, record, check)
        opening_reset.report(c, rx, tx, record, check)
        opening_full.report(c, record, check)
        opening_half.report(c, record, check)
        opening_spots.report(c, record, check)
        opening_return.report(c, routes, record, check)
        opening_render.report(c, idx, motions, record, check)
        # Passes: distinguish requested key, final key, scheduled motions and actual possession.
        passing_keys.report(c, record, check)
        passing_marks.report(c, sc, record, check)
        passing_inputs.report(c, record, check)
        passing_selection.report(c, record, check)
        passing_ranges.report(c, sc, record, check)
        passing_skills.report(c, shop, decoded, record, check)
        passing_intercept.report(c, record, check)
        passing_weights.report(c, record, check)
        passing_flight.report(c, record, check)
        passing_outcomes.report(c, record, check)
        pairs = passing_launch.report(c, events, record, check)
        launches = passing_short.report(c, pairs, record, check)
        launches |= passing_long.report(c, pairs, motions, record, check)
        times = passing_timing.report(c, idx, motions, launches, record, check)
        passing_example.report(c, pairs, times, record, check)
        passing_matrix.report(c, sc, routes, pairs, times, record, check)
        passing_signal.report(c, sc, rx, tx, record, check)
        passing_special.report(c, times, record, check)
        passing_adjust.report(c, times, record, check)
        passing_sender.report(c, launches, record, check)
        passing_receiver.report(c, idx, motions, events, launches, record, check)
        passing_events.report(c, record, check)
        passing_loose.report(c, record, check)
        passing_hud.report(c, sc, record, check)
        passing_relay.report(c, rx, tx, record, check)
        passing_precision.report(c, times, record, check)
        passing_queue.report(c, rx, tx, record, check)
        passing_filter.report(c, record, check)
        passing_records.report(c, record, check)
        passing_finish.report(c, motions, record, check)
        passing_support.report(c, rx, tx, record, check)
        passing_dribble.report(c, sc, idx, motions, selection, tx, record, check)
        projections = passing_playback.report(c, idx, motions, record, check)
        passing_notices.report(c, projections, record, check)
        # From a received ball to the first contact: logic updates before the global actor pass.
        step_frame.report(c, record, check)
        step_keys.report(c, sc, record, check)
        step_dispatch.report(c, record, check)
        step_heading.report(c, record, check)
        step_start.report(c, motions, record, check)
        step_apply.report(c, record, check)
        step_turn.report(c, motions, record, check)
        step_rate.report(c, record, check)
        step_render.report(c, record, check)
        run_clips = step_clips.report(c, idx, motions, record, check)
        step_bounce.report(c, sc, run_clips, record, check)
        step_spatial.report(c, sc, record, check)
        step_tick.report(c, record, check)
        step_meter.report(c, record, check)
        step_energy.report(c, record, check)
        step_dash.report(c, record, check)
        step_speed.report(c, sc, motions, record, check)
        step_bounds.report(c, sc, record, check)
        step_contact.report(c, record, check)
        step_odds.report(c, shop, decoded, record, check)
        step_result.report(c, motions, record, check)
        step_drop.report(c, record, check)
        step_relay.report(c, rx, tx, record, check)
        step_receive.report(c, record, check)
        step_example.report(c, sc, run_clips, record, check)
        # Continue the six players after LOSE. Keep request, possession, and visual cues distinct.
        pick_space.report(c, sc, record, check)
        pick_flight.report(c, record, check)
        pick_ground.report(c, record, check)
        pick_gates.report(c, record, check)
        pick_box.report(c, record, check)
        pick_normal.report(c, motions, record, check)
        pick_held.report(c, record, check)
        pick_dive.report(c, shop, decoded, motions, record, check)
        pick_request.report(c, record, check)
        pick_relay.report(c, rx, tx, record, check)
        pick_host.report(c, rx, record, check)
        pick_receive.report(c, record, check)
        pick_pop.report(c, record, check)
        pick_apply.report(c, record, check)
        pick_award.report(c, record, check)
        pick_handles = pick_render.report(c, sc, record, check)
        pick_history.report(c, sc, record, check)
        pick_view.report(c, record, check)
        pickup_clips = pick_clips.report(c, idx, motions, record, check)
        pick_sample.report(c, sc, idx, pickup_clips, record, check)
        pick_events.report(c, record, check)
        pick_notices.report(c, sc, pickup_clips, record, check)
        pick_quick.report(c, record, check)
        pick_targets.report(c, record, check)
        pick_finish.report(c, sc, record, check)
        pick_pass.report(c, idx, motions, events, record, check)
        pick_chain.report(c, idx, motions, record, check)
        pick_example.report(c, sc, run_clips, pickup_clips, record, check)
        # Role 3 after pickup. A request, Host reply, local action, StealIn and possession are separate.
        steal_keys.report(c, record, check)
        steal_clock.report(c, record, check)
        shot_pairs = steal_targets.report(c, motions, record, check)
        steal_space.report(c, record, check)
        steal_modes.report(c, record, check)
        steal_adjust.report(c, rx, record, check)
        steal_zone.report(c, record, check)
        steal_odds.report(c, record, check)
        steal_draw.report(c, record, check)
        steal_calls.report(c, shop, decoded, record, check)
        steal_relay.report(c, rx, tx, record, check)
        steal_host.report(c, record, check)
        steal_pop.report(c, record, check)
        steal_apply.report(c, record, check)
        steal_effects.report(c, record, check)
        steal_event.report(c, record, check)
        steal_drop.report(c, record, check)
        steal_history.report(c, record, check)
        defense_clips = steal_clips.report(c, idx, motions, record, check)
        steal_track.report(c, sc, idx, defense_clips, record, check)
        steal_notices.report(c, sc, defense_clips, record, check)
        steal_view.report(c, defense_clips, record, check)
        steal_sounds.report(c, sc, defense_clips, pick_handles, record, check)
        steal_finish.report(c, record, check)
        steal_counter.report(c, record, check)
        steal_pass.report(c, events, record, check)
        steal_example.report(c, sc, run_clips, pickup_clips, defense_clips, shot_pairs, record, check)
        # 22:2 → 11:3. Split the character, both ball clocks, Host totals and screen changes.
        jumper_attempt.report(c, record, check)
        jumper_draw.report(c, record, check)
        jumper_route.report(c, motions, record, check)
        jump_clips = jumper_play.report(c, idx, motions, record, check)
        jump_origin = jumper_origin.report(c, sc, jump_clips, sc.origins, record, check)
        jump_book = jumper_pool.report(c, sc, record, check)
        jumper_relay.report(c, jump_clips, record, check)
        jumper_notices.report(c, sc, jump_clips, record, check)
        jumper_release.report(c, jump_clips, jump_book, record, check)
        jumper_expiry.report(c, record, check)
        jumper_score.report(c, record, check)
        jumper_curve.report(c, jump_book, jump_origin, record, check)
        jumper_ball.report(c, jump_clips, jump_book, jump_origin, record, check)
        jumper_edges.report(c, jump_book, record, check)
        jumper_sounds.report(c, sc, jump_book, pick_handles, record, check)
        jumper_shared.report(c, jump_book, jump_origin, record, check)
        jumper_view.report(c, jump_book, jump_origin, jump_clips, record, check)
        jumper_order.report(c, jump_clips, defense_clips, record, check)
        jumper_flight.report(c, jump_clips, jump_book, jump_origin, record, check)
        jumper_side.report(c, sc, jump_origin, record, check)
        jumper_example.report(
            c,
            sc,
            run_clips,
            pickup_clips,
            defense_clips,
            shot_pairs,
            jump_clips,
            jump_book,
            jump_origin,
            record,
            check,
        )
        # 11:3 miss → rebound (16) or tip-in (18). Keep proposals, playback and awards separate.
        rebound_clips = board_clips.report(c, idx, motions, record, check)
        board_input.report(c, record, check)
        board_gate.report(c, record, check)
        board_context.report(c, record, check)
        board_reach.report(c, record, check)
        board_direction.report(c, record, check)
        board_predict.report(c, jump_book, rebound_clips, record, check)
        board_style.report(c, record, check)
        board_host.report(c, record, check)
        board_relay.report(c, record, check)
        board_apply.report(c, record, check)
        board_shape.report(c, sc.board_tracks, rebound_clips, record, check)
        board_touch.report(c, rebound_clips, record, check)
        board_render.report(c, sc, rebound_clips, record, check)
        board_second.report(c, record, check)
        board_finish.report(c, record, check)
        board_origin.report(c, sc, rebound_clips, sc.origins, sc.track_gaps, jump_book, record, check)
        board_follow.report(c, sc, rebound_clips, sc.origins, jump_book, record, check)
        board_return.report(c, rebound_clips, jump_book, record, check)
        board_release.report(c, sc, rebound_clips, sc.origins, jump_book, record, check)
        drop_frames = board_live.report(c, jump_book, jump_clips, defense_clips, rebound_clips, record, check)
        contests = board_example.report(
            c, drop_frames, jump_book, sc.board_tracks, rebound_clips, record, check
        )
        board_chain.report(
            c, sc, contests, drop_frames, jump_book, sc.board_tracks, sc.origins, rebound_clips, record, check
        )
        block_book = block_route.report(c, motions, record, check)
        defense = block_clips.report(c, sc, idx, motions, record, check)
        block_prior.report(c, block_book, jump_book, jump_clips, defense_clips, drop_frames, record, check)
        shooters = block_range.report(c, block_book, idx, motions, record, check)
        block_start.report(c, block_book, motions, shooters, jump_book, record, check)
        block_draw.report(c, record, check)
        block_adjust.report(c, block_book, record, check)
        targets = block_predict.report(
            c, block_book, sc, shooters, defense, sc.origins, sc.track_gaps, jump_book, record, check
        )
        markers = block_vector.report(c, defense, shooters, sc.block_tracks, targets, jump_book, record, check)
        block_host.report(c, record, check)
        block_relay.report(c, shooters, defense, jump_book, targets, markers, record, check)
        block_apply.report(c, record, check)
        block_second.report(c, block_book, shop, decoded, record, check)
        block_notices.report(c, motions, defense, record, check)
        block_render.report(c, defense, jump_book, record, check)
        block_ball.report(c, shooters, defense, jump_book, targets, markers, record, check)
        blocks = block_example.report(
            c, block_book, shooters, defense, jump_book, targets, markers, idx, motions, record, check
        )
        block_race.report(c, blocks, record, check)
        block_next.report(c, blocks, rebound_clips, record, check)
        drive = block_drive.report(c, block_book, idx, motions, sc.drive_tracks, record, check)
        block_contact.report(c, block_book, drive, defense, sc, record, check)
        block_retry.report(c, block_book, sc, idx, motions, drive, defense, jump_book, record, check)
        pieces = retry_play.report(c, sc, idx, motions, block_book, drive, defense, record, check)
        retry_select.report(c, pieces, jump_book, record, check)
        retry_notices.report(c, block_book, record, check)
        retries = retry_clock.report(c, pieces, jump_book, record, check)
        retry_cache.report(c, retries, pieces, jump_book, record, check)
        retry_due.report(c, block_book, retries, jump_book, record, check)
        hosts = retry_host.report(c, retries, record, check)
        retry_score.report(c, retries, hosts, record, check)
        drawings = retry_view.report(c, retries, pieces, jump_book, defense, drive, record, check)
        flights = retry_ball.report(c, retries, pieces, drawings, record, check)
        retry_sounds.report(c, retries, pieces, flights, hosts, record, check)
        entries = retry_gate.report(c, retries, flights, record, check)
        trials = retry_reach.report(c, retries, entries, rebound_clips, record, check)
        claims = retry_claim.report(c, retries, hosts, trials, record, check)
        retry_award.report(c, retries, flights, claims, rebound_clips, sc.board_tracks, record, check)
        # Historical names are comparisons only. Derive all current cells, gates and events from this build.
        old_classes = legacy_court.report(c, motions, rx, tx, record, check)
        legacy_layout.report(c, old_classes, record, check)
        counter_map = playdata.report(c, motions, block_book, record, check)
        play_modes.report(c, old_classes, record, check)
        play_totals.report(c, record, check)
        stores = play_writes.report(c, counter_map, motions, block_book, record, check)
        block_records.report(c, counter_map, motions, block_book, stores, idx, defense, record, check)
        board_records.report(c, flights, claims, rebound_clips, record, check)
        # Q to the original target, standing D, FakeEnd, release and assist tests on each machine.
        assist_ball.report(c, idx, motions, record, check)
        assist_kind.report(c, record, check)
        assist_records.report(c, record, check)
        assist_paths.report(c, record, check)
        assist_extra.report(c, record, check)
        lanes, passes = assist_pass.report(c, idx, motions, pairs, launches, times, record, check)
        assist_shot.report(c, record, check)
        assist_turn.report(c, block_book, motions, record, check)
        shots = assist_clock.report(c, idx, motions, jump_book, record, check)
        foci = assist_aim.report(c, sc, shots, lanes, jump_book, record, check)
        attempts = assist_series.report(c, block_book, shots, passes, lanes, foci, jump_book, record, check)
        assist_sides.report(c, shots, passes, attempts, record, check)
        assist_board.report(c, sc, rebound_clips, jump_book, record, check)
        gauge_start.report(c, record, check)
        gauge_book = gauge_source.report(c, record, check)
        gauge_meter.report(c, gauge_book, record, check)
        gauge_events.report(c, gauge_book, record, check)
        gauge_space.report(c, record, check)
        gauge_relay.report(c, rx, tx, record, check)
        gauge_clock.report(c, record, check)
        gauge_rate.report(c, record, check)
        gauge_cues.report(c, record, check)
        gauge_sound.report(c, sc, pick_handles, record, check)
        gauge_points.report(c, gauge_book, record, check)
        gauge_order.report(c, record, check)
        gauge_series.report(c, gauge_book, shots, passes, attempts, record, check)
        gauge_atlas.report(c, sc, record, check)
        gauge_tags.report(c, record, check)
        gauge_hud.report(c, record, check)
        # The two alley-oop routes: partner's Alleyoop vs 24 PassOut / rebound / tip-in.
        relay_clips = alley_probe.collect(idx, motions)
        alley_catalog.report(c, idx, motions, relay_clips, sc.alley_tracks, record, check)
        alley_entry.report(c, shop, decoded, record, check)
        alley_guard.report(c, record, check)
        relay_queries = alley_launch.report(c, events, relay_clips, record, check)
        alley_link.report(c, idx, motions, relay_clips, relay_queries, record, check)
        relay_presses = alley_window.report(c, relay_clips, record, check)
        alley_finish.report(c, relay_clips, sc.alley_tracks, record, check)
        alley_cover.report(c, record, check)
        alley_rate.report(c, record, check)
        relay_aim = alley_aim.report(c, sc, relay_clips, block_book, jump_book, record, check)
        relay_clock = alley_clock.report(c, relay_clips, relay_aim, jump_book, record, check)
        alley_score.report(c, relay_clips, relay_aim, jump_book, relay_presses, relay_clock, record, check)
        lobs = alley_lob.report(c, relay_clips, sc.alley_tracks, record, check)
        returns = alley_board.report(c, lobs, rebound_clips, sc.board_tracks, record, check)
        replays = alley_follow.report(c, sc, relay_clips, rebound_clips, jump_book, returns, record, check)
        alley_sound.report(c, sc, idx, relay_clips, pick_handles, record, check)
        # Same attack from the defender's side; separate the two local timelines and Host order.
        deny_entry.report(c, block_book, record, check)
        keyframes = deny_keys.report(c, sc, relay_clips, block_book, record, check)
        deny_gate.report(c, relay_clips, record, check)
        deny_clock.report(c, relay_presses, record, check)
        deny_draw.report(c, record, check)
        deny_vector.report(c, sc, relay_clips, keyframes, defense, relay_aim, jump_book, record, check)
        deny_meter.report(c, relay_clips, block_book, counter_map, record, check)
        scenes, trials = deny_steps.report(
            c,
            relay_clips,
            block_book,
            counter_map,
            relay_presses,
            relay_clock,
            relay_aim,
            jump_book,
            returns,
            replays,
            record,
            check,
        )
        starts = deny_reply.report(c, defense, scenes, trials, record, check)
        runs = deny_game.report(c, scenes, trials, starts, record, check)
        deny_race.report(c, scenes, trials, starts, record, check)
        deny_score.report(c, scenes, runs, relay_presses, relay_clips, returns, record, check)
        hits = deny_second.report(c, block_book, scenes, trials, record, check)
        deny_catch.report(c, scenes, trials, starts, hits, record, check)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true', help='Compare Markdown instead of replacing files')
    cli.add_argument('--export', action='store_true', help='Write local evidence tables to .cache/audit')
    args = cli.parse_args()
    run(args.check, args.export)
