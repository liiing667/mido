# SPDX-FileCopyrightText: 2017 Ole Martin Bjorndalen <ombdalen@gmail.com>
#
# SPDX-License-Identifier: MIT

DEFAULT_TEMPO = 500000


def tick2second(tick, ticks_per_beat, tempo):
    """Convert absolute time in ticks to seconds.

    Returns absolute time in seconds for a chosen MIDI file time resolution
    (ticks/pulses per quarter note, also called PPQN) and tempo (microseconds
    per quarter note).
    """
    scale = tempo * 1e-6 / ticks_per_beat
    return tick * scale


def second2tick(second, ticks_per_beat, tempo):
    """Convert absolute time in seconds to ticks.

    Returns absolute time in ticks for a chosen MIDI file time resolution
    (ticks/pulses per quarter note, also called PPQN) and tempo (microseconds
    per quarter note). Normal rounding applies.
    """
    scale = tempo * 1e-6 / ticks_per_beat
    return int(round(second / scale))


def bpm2tempo(bpm, time_signature=(4, 4)):
    """Convert BPM (beats per minute) to MIDI file tempo (microseconds per
    quarter note).

    Depending on the chosen time signature a bar contains a different number of
    beats. These beats are multiples/fractions of a quarter note, thus the
    returned BPM depend on the time signature. Normal rounding applies.
    """
    return int(round(60 * 1e6 / bpm * time_signature[1] / 4.))


def tempo2bpm(tempo, time_signature=(4, 4)):
    """Convert MIDI file tempo (microseconds per quarter note) to BPM (beats
    per minute).

    Depending on the chosen time signature a bar contains a different number of
    beats. The beats are multiples/fractions of a quarter note, thus the
    returned tempo depends on the time signature denominator.
    """
    return 60 * 1e6 / tempo * time_signature[1] / 4.


def build_tempo_map(messages, default_tempo=DEFAULT_TEMPO):
    """Build a tempo map from an iterable of MIDI messages.

    Messages must carry delta times in ticks.  Returns a list of
    ``(tick, tempo)`` pairs sorted by absolute tick.  The first entry
    is always ``(0, <initial tempo>)``.  Only ``set_tempo`` meta
    messages affect the map; ``default_tempo`` (500000 µs/beat,
    i.e. 120 BPM) is used until the first ``set_tempo`` is seen.
    """
    tempo_map = []
    current_tick = 0
    current_tempo = default_tempo

    for msg in messages:
        current_tick += msg.time
        if msg.type == 'set_tempo':
            if not tempo_map:
                tempo_map.append((0, current_tempo))
            current_tempo = msg.tempo
            tempo_map.append((current_tick, current_tempo))

    if not tempo_map:
        tempo_map.append((0, current_tempo))

    return tempo_map


def tick2time(tick, ticks_per_beat, tempo_map):
    """Convert absolute ticks to absolute time (seconds) using a tempo map.

    ``tempo_map`` is a sequence of ``(tick, tempo)`` pairs sorted by
    tick, as returned by `build_tempo_map`.  The first entry must
    start at tick 0.  ``ticks_per_beat`` is the MIDI file resolution
    (PPQN).

    The conversion walks through each tempo segment, computing the
    time contribution with `tick2second` and summing them.
    """
    total_time = 0.0
    prev_tick = 0
    prev_tempo = tempo_map[0][1]

    for seg_tick, seg_tempo in tempo_map[1:]:
        if tick <= prev_tick:
            break
        seg_end = min(tick, seg_tick)
        seg_delta = seg_end - prev_tick
        total_time += tick2second(seg_delta, ticks_per_beat, prev_tempo)
        prev_tick = seg_tick
        prev_tempo = seg_tempo

    if tick > prev_tick:
        seg_delta = tick - prev_tick
        total_time += tick2second(seg_delta, ticks_per_beat, prev_tempo)

    return total_time


def time2tick(time, ticks_per_beat, tempo_map):
    """Convert absolute time (seconds) to absolute ticks using a tempo map.

    Inverse of `tick2time`::

        time2tick(tick2time(t, ...), ...) == t

    ``tempo_map`` is a sequence of ``(tick, tempo)`` pairs as returned
    by `build_tempo_map`.  Full segments add the exact tick count
    (avoiding floating-point round-trip drift); only the final partial
    segment uses `second2tick`.
    """
    remaining = time
    total_ticks = 0
    prev_tick = 0
    prev_tempo = tempo_map[0][1]

    for seg_tick, seg_tempo in tempo_map[1:]:
        seg_delta = seg_tick - prev_tick
        seg_time = tick2second(seg_delta, ticks_per_beat, prev_tempo)

        if remaining >= seg_time:
            total_ticks += seg_delta
            remaining -= seg_time
        else:
            total_ticks += second2tick(remaining, ticks_per_beat, prev_tempo)
            remaining = 0.0
            break

        prev_tick = seg_tick
        prev_tempo = seg_tempo

    if remaining > 0.0:
        total_ticks += second2tick(remaining, ticks_per_beat, prev_tempo)

    return total_ticks
