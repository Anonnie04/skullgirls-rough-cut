"""Bind the original viewport for flight cancel records omitted by the old survey."""
from functools import partial
from roster_move_camera import _bounds


def configure(oracle):
    scene=oracle.collision
    create=scene.participants
    def record(point,apply,index):
        if 200<=point.current<=219:
            # FUN_004981d0 publishes these through 00498423 before the
            # record evaluator reads its camera/ceiling expressions.
            _bounds(point)
        return apply(index)
    def participants(*args):
        pair=create(*args)
        for point in pair:
            if point.tables.arguments[2]=='painwheel':
                point.apply_record=partial(record,point,point.apply_record)
        return pair
    scene.participants=participants
