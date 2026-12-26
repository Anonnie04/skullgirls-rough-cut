"""Declared three-member stage arrays around the unchanged native tag helper.

The old two-member adapter remains byte-stable for its sealed banks. This
scoped extension changes only construction of the six actor-pointer inputs,
then reuses its original x86 dispatch and post-prefix publications.
"""
import team_native_handoff as two
import parasoul_regular_tags as clocks


def members(native,actors,enemy,player,operation):
    if player not in (1,2) or set(actors)!={0,1,2}:raise ValueError('Expected three absolute team slots')
    cpu=enemy.native.cpu
    if any(a.native.cpu is not cpu for a in actors.values()):raise ValueError('Actors must share one original machine')
    offset=(player-1)*3;values=[0]*6
    for slot,actor in actors.items():values[offset+slot]=actor.actor
    values[3-offset]=enemy.actor
    put=native.put;address=operation[0];calls=0
    def declared(address_,fmt,*args):
        nonlocal calls
        if address_==address and fmt=='6I':args=values;calls+=1
        return put(address_,fmt,*args)
    native.put=declared
    try:result=operation[1]()
    finally:native.put=put
    if calls!=1:raise RuntimeError('Native helper actor-array publication changed')
    return result


def publish(native,actors,active,enemy,player,order):
    reserve=actors[order[1]]
    return members(native,actors,enemy,player,(0x20a2000+0x1d4,
        lambda:clocks.publish(native,actors[active],reserve,enemy,player,active,order)))


def regular_tag(actors,enemy,player,old_slot,new_slot,order):
    incoming,outgoing=actors[new_slot],actors[old_slot]
    result=members(incoming.native,actors,enemy,player,(outgoing.viewport.base+0x1d4,
        lambda:two.regular_tag(incoming,outgoing,enemy,player,old_slot,new_slot,order=order)))
    for actor in actors.values():actor.point=incoming.actor
    return result
