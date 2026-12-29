"""Load both authored fighter tables for a non-mirror paired replay.

The roster reference already instantiates each side from collision.sides.
Its older survey restricts opponents to Filia or a mirror. This adapter
removes only that survey restriction, retaining each side's original data,
input stream, entry functions, scripts, geometry, and collision routines.
"""
from types import MethodType
from filia_reference import UnsupportedTransition


def configure(oracle):
    ordinary = oracle.run_case

    def run_case(self, case):
        character, opponent = case['character'], case['opponent']
        if opponent in (character, 'filia'):
            yield from ordinary(case)
            return
        if case.get('requires') or 'recovery_source' in case:
            raise UnsupportedTransition('scenario requires a separate setup')
        if case['player'] not in (1, 2):
            raise ValueError('Expected an absolute player assignment')
        names = (character, opponent) if case['player'] == 1 else (opponent, character)
        self.collision.sides = tuple(self.table(name) for name in names)
        self.collision.meter = case.get('meter', (500, 500))
        self.native.put(0xc5efe4, 'I', 0)
        first, second = zip(*case['frames'], strict=True)
        yield from self.run(first, p2_inputs=second, right=case['facing_right'],
                            gap=case['gap'], x=case.get('x'))

    oracle.run_case = MethodType(run_case, oracle)
