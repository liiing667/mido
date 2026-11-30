# SPDX-FileCopyrightText: 2017 Ole Martin Bjorndalen <ombdalen@gmail.com>
#
# SPDX-License-Identifier: MIT

from mido.midifiles.units import bpm2tempo, second2tick, tempo2bpm, tick2second


def test_tempo2bpm():
    # default tempo (500000 ms per quarter note)
    assert tempo2bpm(500000) == 120
    assert tempo2bpm(1000000) == 60
    # x/4 time signature: 4 beats (quarter notes) per bar
    # 60 bpm: 1 beat / sec = 1 quarter note / sec: 1 sec / quarter note
    assert tempo2bpm(1000000, time_signature=(4, 4)) == 60
    # 120 bpm: 2 beat / sec = 2 quarter note / sec: 0.5 sec / quarter note
    assert tempo2bpm(500000, time_signature=(4, 4)) == 120
    assert tempo2bpm(500000, time_signature=(3, 4)) == 120  # 3/4 is the same
    # x/2 time signature: 2 beats (half notes) per bar
    # 60 bpm: 1 beat / sec = 2 quarter note / sec: 0.5 sec / quarter note
    assert tempo2bpm(500000, time_signature=(2, 2)) == 60
    # 120 bpm: 2 beat / sec = 4 quarter note / sec: 0.25 sec / quarter note
    assert tempo2bpm(250000, time_signature=(2, 2)) == 120
    assert tempo2bpm(250000, time_signature=(3, 2)) == 120  # 3/2 is the same
    # x/8 time signature: 8 beats (eighth notes) per bar
    # 60 bpm: 1 beat / sec = 0.5 quarter note / sec: 2 sec / quarter note
    assert tempo2bpm(2000000, time_signature=(8, 8)) == 60
    # 120 bpm: 2 beat / sec = 1 quarter note / sec: 1 sec / quarter note
    assert tempo2bpm(1000000, time_signature=(8, 8)) == 120
    assert tempo2bpm(1000000, time_signature=(8, 8)) == 120  # 6/8 is the same


def test_bpm2tempo():
    # default tempo (500000 ms per quarter note)
    assert bpm2tempo(60) == 1000000
    assert bpm2tempo(120) == 500000
    # x/4 time signature: 4 beats (quarter notes) per bar
    # 60 bpm: 1 beat / sec = 1 quarter note / sec: 1 sec / quarter note
    assert bpm2tempo(60, time_signature=(4, 4)) == 1000000
    # 120 bpm: 2 beat / sec = 2 quarter note / sec: 0.5 sec / quarter note
    assert bpm2tempo(120, time_signature=(4, 4)) == 500000
    assert bpm2tempo(120, time_signature=(3, 4)) == 500000  # 3/4 is the same
    # x/2 time signature: 2 beats (half notes) per bar
    # 60 bpm: 1 beat / sec = 2 quarter note / sec: 0.5 sec / quarter note
    assert bpm2tempo(60, time_signature=(2, 2)) == 500000
    # 120 bpm: 2 beat / sec = 4 quarter note / sec: 0.25 sec / quarter note
    assert bpm2tempo(120, time_signature=(2, 2)) == 250000
    assert bpm2tempo(120, time_signature=(3, 2)) == 250000  # 3/2 is the same
    # x/8 time signature: 8 beats (eighth notes) per bar
    # 60 bpm: 1 beat / sec = 0.5 quarter note / sec: 2 sec / quarter note
    assert bpm2tempo(60, time_signature=(8, 8)) == 2000000
    # 120 bpm: 2 beat / sec = 1 quarter note / sec: 1 sec / quarter note
    assert bpm2tempo(120, time_signature=(8, 8)) == 1000000
    assert bpm2tempo(120, time_signature=(8, 8)) == 1000000  # 6/8 is the same


# TODO: these tests could be improved with better test values such as
# edge cases.
def test_tick2second():
    # default tempo (500000 ms per quarter note)
    assert tick2second(1, ticks_per_beat=100, tempo=500000) == 0.005
    assert tick2second(2, ticks_per_beat=100, tempo=100000) == 0.002


def test_second2tick():
    # default tempo (500000 ms per quarter note)
    assert second2tick(0.001, ticks_per_beat=100, tempo=500000) == 0
    assert second2tick(0.004, ticks_per_beat=100, tempo=500000) == 1
    assert second2tick(0.005, ticks_per_beat=100, tempo=500000) == 1
    assert second2tick(0.0015, ticks_per_beat=100, tempo=100000) == 2
    assert second2tick(0.0025, ticks_per_beat=100, tempo=100000) == 2


def test_build_tempo_map_no_messages():
    from mido.midifiles.units import build_tempo_map, DEFAULT_TEMPO
    assert build_tempo_map([]) == [(0, DEFAULT_TEMPO)]


def test_build_tempo_map_no_tempo_change():
    from mido import Message
    from mido.midifiles.units import build_tempo_map, DEFAULT_TEMPO
    messages = [
        Message('note_on', note=64, velocity=100, time=100),
        Message('note_off', note=64, velocity=100, time=100),
    ]
    assert build_tempo_map(messages) == [(0, DEFAULT_TEMPO)]


def test_build_tempo_map_with_tempo_change():
    from mido import Message, MetaMessage
    from mido.midifiles.units import build_tempo_map
    messages = [
        Message('note_on', note=64, velocity=100, time=0),
        MetaMessage('set_tempo', tempo=400000, time=960),
        Message('note_off', note=64, velocity=100, time=480),
    ]
    assert build_tempo_map(messages) == [(0, 500000), (960, 400000)]


def test_build_tempo_map_multiple_tempo_changes():
    from mido import MetaMessage
    from mido.midifiles.units import build_tempo_map
    messages = [
        MetaMessage('set_tempo', tempo=400000, time=480),
        MetaMessage('set_tempo', tempo=300000, time=480),
    ]
    assert build_tempo_map(messages) == [(0, 500000), (480, 400000), (960, 300000)]


def test_tick2time_constant_tempo():
    from mido.midifiles.units import tick2time
    tempo_map = [(0, 500000)]
    # 480 ticks at 120 BPM (500000) = 0.5 seconds
    assert tick2time(480, 480, tempo_map) == 0.5
    assert tick2time(960, 480, tempo_map) == 1.0


def test_tick2time_single_tempo_change():
    from mido.midifiles.units import tick2time
    # PPQ 480, tempo 500000 at tick 0, 400000 at tick 960
    tempo_map = [(0, 500000), (960, 400000)]
    # tick 960 -> 1.0s at 500000
    assert tick2time(960, 480, tempo_map) == 1.0
    # tick 1440 -> 1.0 + 480*400000/(480*1e6) = 1.0 + 0.4 = 1.4
    assert tick2time(1440, 480, tempo_map) == 1.4


def test_time2tick_constant_tempo():
    from mido.midifiles.units import time2tick
    tempo_map = [(0, 500000)]
    assert time2tick(0.5, 480, tempo_map) == 480
    assert time2tick(1.0, 480, tempo_map) == 960


def test_time2tick_single_tempo_change():
    from mido.midifiles.units import time2tick
    tempo_map = [(0, 500000), (960, 400000)]
    assert time2tick(1.0, 480, tempo_map) == 960
    assert time2tick(1.4, 480, tempo_map) == 1440


def test_roundtrip_exact_single_tempo_change():
    """The exact test case from the user: PPQ=480, tempo 500000->400000 at tick 960, end at tick 1440."""
    from mido.midifiles.units import tick2time, time2tick
    ppq = 480
    tempo_map = [(0, 500000), (960, 400000)]
    target_tick = 1440
    time_val = tick2time(target_tick, ppq, tempo_map)
    roundtrip_tick = time2tick(time_val, ppq, tempo_map)
    assert roundtrip_tick == target_tick


def test_roundtrip_exact_at_tempo_boundary():
    """Roundtrip must be exact at the tempo-change boundary."""
    from mido.midifiles.units import tick2time, time2tick
    ppq = 480
    tempo_map = [(0, 500000), (960, 400000)]
    time_val = tick2time(960, ppq, tempo_map)
    roundtrip_tick = time2tick(time_val, ppq, tempo_map)
    assert roundtrip_tick == 960


def test_roundtrip_many_segments():
    """Roundtrip error must not grow with cumulative segments."""
    from mido.midifiles.units import tick2time, time2tick, build_tempo_map
    from mido import MetaMessage
    
    ppq = 480
    messages = []
    for i in range(500):
        messages.append(MetaMessage('set_tempo', tempo=500000 if i % 2 == 0 else 400000, time=480))
    
    tempo_map = build_tempo_map(messages)
    total_ticks = 500 * 480  # 240000
    
    time_val = tick2time(total_ticks, ppq, tempo_map)
    roundtrip_tick = time2tick(time_val, ppq, tempo_map)
    assert roundtrip_tick == total_ticks


def test_roundtrip_random_positions():
    """Roundtrip must be exact for random tick positions within the tempo map."""
    import random
    from mido.midifiles.units import tick2time, time2tick, build_tempo_map
    from mido import MetaMessage
    
    random.seed(12345)
    ppq = 480
    messages = []
    for i in range(100):
        tempo = random.choice([500000, 400000, 300000, 600000])
        messages.append(MetaMessage('set_tempo', tempo=tempo, time=480))
    
    tempo_map = build_tempo_map(messages)
    total_ticks = 100 * 480
    
    for _ in range(500):
        tick = random.randint(0, total_ticks)
        time_val = tick2time(tick, ppq, tempo_map)
        roundtrip_tick = time2tick(time_val, ppq, tempo_map)
        assert roundtrip_tick == tick


def test_tick2time_before_first_tempo_change():
    """Ticks before the first tempo change use the initial tempo."""
    from mido.midifiles.units import tick2time
    tempo_map = [(0, 500000), (960, 400000)]
    assert tick2time(480, 480, tempo_map) == 0.5


def test_time2tick_zero():
    """Time zero always maps to tick zero."""
    from mido.midifiles.units import time2tick
    tempo_map = [(0, 500000), (960, 400000)]
    assert time2tick(0.0, 480, tempo_map) == 0
