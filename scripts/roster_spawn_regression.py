"""Export and audit Preview 9 spawned-object regressions against the saved x86 traces."""

import argparse
import ast
from collections import Counter, defaultdict
import hashlib
from pathlib import Path
import re
import zlib

from roster_build_delta import first_change
from roster_reference_delta import CONTROL, display, escape, original, prefix_change, runner
import roster_spawn_audit as spawn
from roster_inventory import CHARACTERS, ROOT

# Per fighter: input and report identities, then the ordered uncompressed
# originals for every Preview 9 case and each corresponding W24 child stop.
# Recompressing a trace cannot change the second digest. Replacing a trace
# inside the same reference bank must still invalidate the audit.
PINS = {
    "parasoul": ("b84517741a9ff28dd910d61e8f53ff910d053b9ab6bda894b8d805e4c37b7bc8",
                  "238ed448f557f33e030758525e6418f3ddbf57c7865202efdb93a79074f4dd3a"),
    "peacock": ("4cfb5cba87a8a462b6008efad3293478580951567e6b93f26636bb84109cbf86",
                 "f863e0a62f3d4767d680a30fa945203dcef9ea0f42ca7ce0ad21f8498b71a7e3"),
    "umbrella": ("44af944f64f41537bd7cab1f282e65637405aba07e720af33f6446190f3a2ac9",
                  "427391e267d661b2d6c06b26d99b666a84483ef9651354b98514d76d60bd34a0"),
    "cerebella": ("ee9fe00969feefbd062a14e609f59fafe687d2429620771b57b3b3beeb649326",
                   "437ffac237a05e290565987263fb320c0c798b64f1ace3af61bb07159ce48b33"),
    "msfortune": ("5427515821cb5491e817d97a6ebcde6cc02371d1323aafd4b023bea8d827ad36",
                   "ed9bb15cfb69692cf60eaf6d848780c181162da77c97b42378de514d7d74e1c0"),
    "painwheel": ("1dbceb689d13151e55cec52372586bf64dc4b7b050de57aac9c685ebca8b317a",
                   "6a00ae3e3701748c123358b1ce2f190a3d098e11174072b4414f865bddc7265c"),
    "valentine": ("a939b002fb89fd9f976c5573a28591253d89fff4673857991329584262b03f53",
                   "6ad8c2aedf091a0ac0a4f593d1d7cfc800a72e01ca46d93388ea80ee40552679"),
    "double": ("13717d9d655e54c7946d0e17d68e85fdb3b94571747110c1453a4f3004dc8f51",
                "857359b8eee0d410443302eb28cdfc12dc4913173b528c31e3c2371077d5de37"),
    "squigly": ("81a92df54efb8143b9f57ef4ab7e9712c6a943b00540ebc5f38886dcc644c3a9",
                 "ad0146884b1100f4673daef40e6d93244291c2b70457f950d625dbafb5f5126e"),
    "bigband": ("6dea31978c60b54ba878ded264846fff9a13000c3144e0479e03f523b553f23b",
                 "53fc5c1c306da8a95f263e2f5752edb7fee3472b057332fa054b829367a83107"),
    "fukua": ("36b422cc6289631496bbfc8260f12560a90e03294da0bc5e5efefad53343a857",
               "a088dbbafdbcb3e80ca029fb39907c9cf85f5b2fcd617534158b377604fd25e1"),
    "eliza": ("5fa3718e3085f7a5dca48f546b69ff497018a745cd45710523ca0340b16dab8f",
               "7f83d8bbdeb5549441fc20564ca372dc3550d077d9a2c2178bf582fb9e65e12f"),
    "beowulf": ("5b20ad7975aa08a66c74199d3558d5011121a9ac1abab5fee404d31d18d6babe",
                 "3ed3b4d81185c85ead218d2c5afe546c0f4c5440d71d9c2b2a195e5d0535d2c3"),
    "robofortune": ("3a24726a50d35b2d28d13456ba56c4997354fe685b33fc26a88a8990fb7b4756",
                     "a7b86e3eb648c2fe74cd518df5cac744a275dd65d016f25538630622025665ca"),
    "annie": ("de311ac3437c99a42747dd3a553a022d33f309618606ac86f14cca557900feb2",
               "930e8b85ab08298b9527bec78154d3d89305a626a26055acdac467fe6a097312"),
    "blackdahlia": ("160d71d388abb771437d8632c7c6a7a93d2389c706aec040108e8d719f1c7cee",
                     "bd02897e32275d7fce3467d7fc92595c7da595d2c368ea234e344a9ef4df94b5"),
    "marie": ("1ef65885b9745b91e77abaaac01b1f3f8980d685072280184781de4f06b59373",
               "7f0694913822ea16219173a0499082379a8e706aeb2dffdc3abbe06008feb031"),
}
SCOPES = ("full", "targets", "differences")
# Source signatures from Preview 9, excluding adapter registration and cache routing.
RULES = ("encode", "key", "validate", "serialize", "host", "write_trace", "read_trace", "outcome",
         "compare", "check_controls", "run_character")
GRADING = "4c18c699eda8c7578f0d1859dac424dd96e11ae93f7b4235f7e37522f6a6edd1"
FILIA = "555d19568cf58cbb48af030ee3d390712a087bf9e5d39130485225e127b5a6a5"
INVENTORY = "1b09afba3dfbfd5acf59f9439435477077f3e4ed6ad41e9bd22faeb3c7605dcd"
TEAR_SOURCE = "766f31a086118f18c7f4630f39d9dce593a9d536ed220a33ff42984dd2842129"
# Entire 279-tick native observations from separate offline replays. These
# pin the suffix as well as the original lead-in, regardless of host output.
TEAR_ROWS = {
    "parasoul.vs-parasoul.p1.rapid-l.projectile.r":
        "b44a864c3357c93f417569585191a5703dbc2a3cc479b5c7e371d9ab33e6d02c",
    "parasoul.vs-parasoul.p1.rapid-l.projectile.l":
        "d43544b79818927804003bc1ddfc3cdd04eb0ae0e83a7685cd3a5a1835be8258",
    "parasoul.vs-parasoul.p2.rapid-l.projectile.r":
        "2077a02555af2a8501c0d0ad23d9795488482e66386b88bc9adc6e1b48d8a432",
    "parasoul.vs-parasoul.p2.rapid-l.projectile.l":
        "34013c0e9aa4c36e5602cbe6d4315639fccc2674b14a0f8ad58e9aaa66282912",
    "parasoul.vs-filia.p1.rapid-l.projectile.r":
        "1147449bcbfe5044b64ff72bb4f232285cb84393d48661a0f6691e02a6785052",
    "parasoul.vs-filia.p1.rapid-l.projectile.l":
        "5d342a4381610cbe4a0d00d392c29f6c0dad933b7b3de4992c88e34d3070e013",
    "parasoul.vs-filia.p2.rapid-l.projectile.r":
        "d924c7df6b9ca730ac759256af1a9e8d131745d553ae559551220e68626233b3",
    "parasoul.vs-filia.p2.rapid-l.projectile.l":
        "0ac206a0fc6318ebe08fa37a8258ebbf048525cbd237bfb7de3329e3b3c29b66",
}


WEIGHT_SOURCE = "b85074a8e5852d1186aee43d046282ac6b170b21dbf3bc47b0c8f546da362e19"
WEIGHT_ROWS = {
    "peacock.vs-peacock.p1.taunt-heavy-drop.projectile.r":
        "b235c1c89b565a66b9d50d69077e3f85e2f5618a7630792d73e0461e0a89d15b",
    "peacock.vs-peacock.p1.taunt-heavy-drop.projectile.l":
        "1b054b7d384aeea559fd17dd62a655e944ed6edf6db7df0c326db0e7c2fad0b5",
    "peacock.vs-peacock.p2.taunt-heavy-drop.projectile.r":
        "35f216d821eaf412573a10e1cf07352bb9d6e66591e9d40560b19ca4358fc0d7",
    "peacock.vs-peacock.p2.taunt-heavy-drop.projectile.l":
        "1f73723260860bb1199017e4c49d0c04890d9e4151cc063a23b80933a7be2447",
    "peacock.vs-filia.p1.taunt-heavy-drop.projectile.r":
        "5df3f64e2418ccd501fb6b5db4b6f50464e52f255c829322afa1b9629b2f831f",
    "peacock.vs-filia.p1.taunt-heavy-drop.projectile.l":
        "9b24a732415a18bcbb6633bd7fc218867ba083d3bdd3c50c6142ab700b38f116",
    "peacock.vs-filia.p2.taunt-heavy-drop.projectile.r":
        "cf124f8cae3092c123c34a2657513d9060036d4ff240cb387cd79aaa2d5ae1bf",
    "peacock.vs-filia.p2.taunt-heavy-drop.projectile.l":
        "9202a3d62ccea821df23a50ed609cf1046277f7451f4f03aadb03fa75ead124f",
}


def check_weight_facing(case, prior, rows, report, old_bank, bank):
    """Child 39 inherits the orientation of the falling weight that emits it."""
    ident = case["id"]
    if ident not in WEIGHT_ROWS:
        return "Unexpected weight-facing case"
    if (report["reference_hashes"].get("roster_weight_facing.py") != WEIGHT_SOURCE
            or report["reference_key"] != runner.key(report["reference_hashes"])
            or bank != report["reference_key"] or old_bank == bank):
        return "Weight-facing probe requires the new native bank and pinned adapter"
    mirror = case["opponent"] == "peacock"
    tick = 420 if mirror else 422
    if len(prior) != 631 or len(rows) != 631 or prior[:tick] != rows[:tick]:
        return "Weight-facing timeline or earlier observations changed"
    actor, victim = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    right = case["facing_right"] == (case["player"] == 1)
    expected = {actor+"hits": (1, 2), victim+"stop": (0, 11), victim+"life": (14200, 14000),
                victim+"move": (300, 295) if mirror else (277, 272),
                victim+"pose": (821, 816) if mirror else (763, 757),
                victim+"ticks_left": (37 if mirror else 35, 2),
                victim+"facing": (0, 1) if right else (1, 0),
                victim+"vx": (4, -8) if right else (-4, 8),
                victim+"vy": (3.5 if mirror else 0.5, 12)}
    previous, updated = prior[tick], rows[tick]
    delta = {k: (previous.get(k), updated.get(k)) for k in previous.keys() | updated.keys()
             if previous.get(k) != updated.get(k)}
    if delta != expected:
        return f"Unexpected first changed native fields on tick {tick}"
    if runner.key(rows) != WEIGHT_ROWS[ident]:
        return "Different weight-facing x86 observations"
    return None


LASER_SOURCE = "01de11c910dc5de028b8a9ec128d531625e2fad5491d24ce331af1c2060cb6d6"
LASER_ROWS = {
    "robofortune.vs-robofortune.p1.s-laser-l.special.r":
        "79293b7e4c31afd8af2413465d90960742bbb852f762d9789182b53e9d18528d",
    "robofortune.vs-robofortune.p1.s-laser-l.special.l":
        "5b827ae44b4f6ff15ecac12849c2ea7d6aa25dc02d75b3f57c5c82fecdc64ce4",
    "robofortune.vs-robofortune.p2.s-laser-l.special.r":
        "0e8317f65a03136ad3c59bf4ef0e776344471cd606a5710b0ded6db8201440f8",
    "robofortune.vs-robofortune.p2.s-laser-l.special.l":
        "78804bb5134c23e2e5828d840cad88eb6ea917085dd2a2d615b90f42ad55415c",
    "robofortune.vs-filia.p1.s-laser-l.special.r":
        "60e58ece7822d293bfab544ec56450324b9daddd8d9f0eff6520102fd3fe7dc3",
    "robofortune.vs-filia.p1.s-laser-l.special.l":
        "3ed5be36859f55c867267726f91451fc4284b69c022d1774a6e926da051dff5a",
    "robofortune.vs-filia.p2.s-laser-l.special.r":
        "92d203df8c40edc64e9a16941041f7305d4835fe294d19fb3345d8327ea7271a",
    "robofortune.vs-filia.p2.s-laser-l.special.l":
        "309e7394afcd7fbe8531c3d57f23bb70b6a04fc60ef8d1ad79831d41eeb2b756",
    "robofortune.vs-robofortune.p1.s-laser-l.release.r":
        "57d6330c896ce2c5c59451150d0ee487896e39071f3593655945719dcd0c8694",
    "robofortune.vs-robofortune.p1.s-laser-l.release.l":
        "a6c685850f20fb7f45ebdc7ef5c5707ea35ea2f28796fef578538714818e1ced",
    "robofortune.vs-robofortune.p2.s-laser-l.release.r":
        "0ece28e658ef7c350b56229253897e98c5854c929da2c637bf3d9dfe12855f91",
    "robofortune.vs-robofortune.p2.s-laser-l.release.l":
        "623c28c9f51732d88884260f586e9d70219b9839757406e58d046e0e3287821e",
    "robofortune.vs-filia.p1.s-laser-l.release.r":
        "260e669c6bea5dfa4e75c72eb5ac75a15bb273d833241cd05dcd62a309583204",
    "robofortune.vs-filia.p1.s-laser-l.release.l":
        "585caa805f25725f4cd9802fe8a09b3b47461d493e4dc76db93c3048c400ba7d",
    "robofortune.vs-filia.p2.s-laser-l.release.r":
        "230634e6f967fddbb3993def7869e50d67e166a895e80d5a935567f7d8971488",
    "robofortune.vs-filia.p2.s-laser-l.release.l":
        "e637cfb058e10703f2d42dd1b07b0288e2a892926fc4d200cc27b35ea2bae96e",
    "robofortune.vs-robofortune.p1.s-laser-m.special.r":
        "5747f4f71f8870f60e568c6b9916719c41bed476bf53a86e425d0e726d304687",
    "robofortune.vs-robofortune.p1.s-laser-m.special.l":
        "344b2273ff54fafd46199dd2ab4a763dc0ba7926c8818ea7b5083f743c71d2d6",
    "robofortune.vs-robofortune.p2.s-laser-m.special.r":
        "87a62d1a927ba908b687b42a5c46aedca855132f7dbeacc6855765e7b25b1c1a",
    "robofortune.vs-robofortune.p2.s-laser-m.special.l":
        "5b24a48d24d5d505c9b37b8be07cab71af13f46de56878586059b75dfd4e94ab",
    "robofortune.vs-filia.p1.s-laser-m.special.r":
        "1cbf963ced4788c50c1c6ddb623c516251dc2aac2420ee2dde35200afb0fcecf",
    "robofortune.vs-filia.p1.s-laser-m.special.l":
        "f5174e4cead59d5db9b880b5efe3ff344f5045548446b54d7d30c0d0e2715e7f",
    "robofortune.vs-filia.p2.s-laser-m.special.r":
        "4c99c6588e8e41e34b72b5473a3add64ec7688bed475007bc7af7abb6d953752",
    "robofortune.vs-filia.p2.s-laser-m.special.l":
        "142a19a280cf15c3e17e0fd3f1878cce496d44fd248ae3bb7d8a3aa43a038004",
    "robofortune.vs-robofortune.p1.s-laser-m.release.r":
        "c97a1d6e5a8ae0459613f3fcd4cde0cefd14e34fc9d4b61d799b45d6ff5441ab",
    "robofortune.vs-robofortune.p1.s-laser-m.release.l":
        "7e9f8b171c6758ef364de4eb25e65f8cf45daf68947580e671868b8330cb5a10",
    "robofortune.vs-robofortune.p2.s-laser-m.release.r":
        "a66ea72f078b1efced0d5d7727c4ff90b4be28d250da1aa9278ef7238baaa1b0",
    "robofortune.vs-robofortune.p2.s-laser-m.release.l":
        "fbc0e06c49c7273139b59abe81aad0f5a0e1e86aa0afa1bc3f12f2fa529d1ba4",
    "robofortune.vs-filia.p1.s-laser-m.release.r":
        "a9d3630bad19139526f4a866a18c63c015df9da2d7a2e7134cbc193c6cc8a3c8",
    "robofortune.vs-filia.p1.s-laser-m.release.l":
        "e2766b600e26866ba9aceff72d73bbcf5e99439b37dd201a1ea90bf177eb9fae",
    "robofortune.vs-filia.p2.s-laser-m.release.r":
        "2c4187e263491328cfd974fa4df713d6eae77018946f8aa78745dcbac6d2dacc",
    "robofortune.vs-filia.p2.s-laser-m.release.l":
        "2d8201167595c53932ecbf80f11d59a9a662d5f19255af632365c429aa99dba1",
    "robofortune.vs-robofortune.p1.s-laser-h.special.r":
        "4db5554de4271e929f98f9fa7b989f35affe523ee317201c78e62293840a1e95",
    "robofortune.vs-robofortune.p1.s-laser-h.special.l":
        "df0d1885a37ee1c177d5b17d7fc3ee7913451570140ccea99077cd75ca2236f1",
    "robofortune.vs-robofortune.p2.s-laser-h.special.r":
        "dcc4cd42dbca6d1a745a77c732a18d0c9660ed10447606ada989cc56a206a1ba",
    "robofortune.vs-robofortune.p2.s-laser-h.special.l":
        "a217469fe8f7ca20c9c433fed5c94bc647f1ab49cfadb82c91ccbc25d9881ac6",
    "robofortune.vs-filia.p1.s-laser-h.special.r":
        "149b0628ab6a1b1f059f809666a3e15d926626a85a37486d643c14a3dedd5b50",
    "robofortune.vs-filia.p1.s-laser-h.special.l":
        "9b89df67f5b96bf5f3184377b2c621a4db8e45d744d429808a8aba18f8325373",
    "robofortune.vs-filia.p2.s-laser-h.special.r":
        "90ab5f6982c314e085395b620d64f2b828cf71adfe507bb3cf479cccd21b6d7c",
    "robofortune.vs-filia.p2.s-laser-h.special.l":
        "1e541f181e81f9841fa8c5f5ef4d6d085aa44419e63b54ca0518777ea0be014c",
    "robofortune.vs-robofortune.p1.s-laser-h.release.r":
        "aaa3c93a351cd9cb3c09802a8cdf16d7ffedb365479edf532cf6607e3f686067",
    "robofortune.vs-robofortune.p1.s-laser-h.release.l":
        "8de7450bbc3ececb184f289420fc33aa97ce84e72473dbdb96f9a25503ddf036",
    "robofortune.vs-robofortune.p2.s-laser-h.release.r":
        "157862c9ae7483f4c456434026e6ee2e5391e5f685a85d9021f86e2236c86c33",
    "robofortune.vs-robofortune.p2.s-laser-h.release.l":
        "12912461336bc7bccca0a852634bed614cd4260c6d3f1354bdf31020ae41fe42",
    "robofortune.vs-filia.p1.s-laser-h.release.r":
        "94daa25e9834e29a2937d2da5e3d91f291bfb6bc5d541869c4bff30d154677cb",
    "robofortune.vs-filia.p1.s-laser-h.release.l":
        "8a2c9f14f5f15237c69937508de3e80dd169ba9155aa1a85834498bef5624d75",
    "robofortune.vs-filia.p2.s-laser-h.release.r":
        "d88017f7b29cef765171ab8dee8837754b1ffad823eb2d6b350a2836c1c8ff3b",
    "robofortune.vs-filia.p2.s-laser-h.release.l":
        "ee64f812ec36f998569316c10b415c20508007db4998b3687a760b9b5d2106d2",
}


RELEASE_SOURCE = "930d9928fb644712112f352de2fba98e9ce05a5115b6413b95fa1e20c4bbeb7b"
RELEASE_ROWS = {
    "umbrella.vs-umbrella.p1.forward-grab.throw.r":
        "84b63366c1025720ff74263c4786095ac128519b91f7b3ddac14a7523551d5bd",
    "umbrella.vs-umbrella.p1.forward-grab.throw.l":
        "2e9895ad6d4ecb12a45daa8da8335460315e7a2a68092730bc9b79a6fe4275bc",
    "umbrella.vs-umbrella.p2.forward-grab.throw.r":
        "1a890220aa76ab8f3478e7c39def0e8cfb1e1cd883a940ad9ce26caa7b0de202",
    "umbrella.vs-umbrella.p2.forward-grab.throw.l":
        "a3f0b3ea7e9e3c296e01dc60a97854321a04275eef03c3119e887f1521d4b1e7",
    "umbrella.vs-filia.p1.forward-grab.throw.r":
        "94aa7817e49de1adf95f0d2befcca08cb172bc2f76a84870c18081be89dc7343",
    "umbrella.vs-filia.p1.forward-grab.throw.l":
        "9c052cec6a34cb1451563535aedc78d092ee775271a34b22276b1c408efea420",
    "umbrella.vs-filia.p2.forward-grab.throw.r":
        "7fd54e3c365cd09c2aec5c33962a301dcce31414acfd9cdd4e14b696c0a1e3e7",
    "umbrella.vs-filia.p2.forward-grab.throw.l":
        "fafc56ac90c2ffcc8c7962e3a81c5e6ea8baa710bcd45d6daacbcc86087d98d5",
    "umbrella.vs-umbrella.p1.back-grab.throw.r":
        "5c1ad7702fb365198bdd1f89282b6014d5f20a3e7015aa48e66f87def7834b7c",
    "umbrella.vs-umbrella.p1.back-grab.throw.l":
        "7d14ce51d57e5751f6b696ce7f148ec296eaa2d797f83845e261cdad339c5042",
    "umbrella.vs-umbrella.p2.back-grab.throw.r":
        "e8924d0064e955ecc3e739c3df197dc1ee0077c837d5fc2b73bf7e601ce5704d",
    "umbrella.vs-umbrella.p2.back-grab.throw.l":
        "c469cc9b2dd622c51803e3bd50938c5c4374dd2c2128ea7ba9ce43e466425b93",
    "umbrella.vs-filia.p1.back-grab.throw.r":
        "b8bb78efec65fdec850faf19c331ccd46a0fb8e05889db43f4a56c71641d403d",
    "umbrella.vs-filia.p1.back-grab.throw.l":
        "5a82575fc7ed80fea3ea80b7ab0fb4a0300bc1b24db2b43dc18f995f79e92535",
    "umbrella.vs-filia.p2.back-grab.throw.r":
        "1f8e07841bc7ea075784d7572ec6dcea2e881be6fdc984e2e1ebc9bfbab3ac9f",
    "umbrella.vs-filia.p2.back-grab.throw.l":
        "c5164668348534266712eea537d8fa8157dffa9398ec479ee1201902f47b27aa",
    "umbrella.vs-umbrella.p1.air-grab.throw.r":
        "2ef4612d7cd7b5eb6cfc73304a71dd8445c3d8effd076b2415ac21b17e82afd3",
    "umbrella.vs-umbrella.p1.air-grab.throw.l":
        "93b4b09dbb5c882dd1c2a1b4554a4e4beb75f8f3f1e0f46e471206c19eb0059b",
    "umbrella.vs-umbrella.p2.air-grab.throw.r":
        "c2b2052ce49706246b60853d0c291219bff67d5c6a86ff4094b5905b449e057e",
    "umbrella.vs-umbrella.p2.air-grab.throw.l":
        "fbeefb8353bc82939a4c05cf718e7831c08452a5769c92c869db3dbd9fc2471b",
    "umbrella.vs-filia.p1.air-grab.throw.r":
        "73553c1910833cd56f6981c492d2c090412eead1a37aeb5e8f435de6b3710738",
    "umbrella.vs-filia.p1.air-grab.throw.l":
        "dcbee6a32d23f9cf5e3330ec40e24e1e49f65e597de414f38f1907a2f25b2c3a",
    "umbrella.vs-filia.p2.air-grab.throw.r":
        "37b458335e8b58985c3b3fd0ca782067377b79774ed07205b0507a6162e068e0",
    "umbrella.vs-filia.p2.air-grab.throw.l":
        "586e9aaee33d264ff8dea1357271b3f4460f45c1fc4814d9b60568bc4149d389",
}


def check_release_stop(case, prior, rows, report, old_bank, bank):
    """A released throw recipient enters the same tick's freeze scan."""
    ident = case["id"]
    air = ".air-grab." in ident
    if (ident not in RELEASE_ROWS or case["category"] != "throw"
            or case["expected_move"] != (198 if air else 187)):
        return "Unexpected throw release case"
    if (report["reference_hashes"].get("roster_release_stop.py") != RELEASE_SOURCE
            or report["reference_key"] != runner.key(report["reference_hashes"])
            or bank != report["reference_key"] or old_bank == bank):
        return "Throw release probe requires the new native bank and pinned adapter"
    tick, length = (72, 177) if air else (76, 169)
    if len(prior) != length or len(rows) != length or prior[:tick] != rows[:tick]:
        return "Throw release timeline or earlier observations changed"
    victim = "p2_" if case["player"] == 1 else ""
    stop = victim + "stop"
    for offset in range(3):
        before, after = prior[tick+offset], rows[tick+offset]
        if before[stop] != 3-offset or after != {**before, stop: 2-offset}:
            return f"Unexpected throw release fields on tick {tick+offset}"
    record = victim + "record"
    if (prior[tick+3][record] != 20 or rows[tick+3][record] != 45
            or rows[tick+3][victim+"vy"] != -1.5):
        return f"Missing helper capture on tick {tick+3}"
    if runner.key(rows) != RELEASE_ROWS[ident]:
        return "Different throw release x86 observations"
    return None


MOTION_SOURCE = "9f534fccdcf399deea3787b6f89671e8b893a875354666a96de370ca6a76991c"
MOTION_ROWS = {
    "annie.vs-annie.p1.s-northknuckle-h.special.r":
        (43, "9770015bee3bfa361d5d35668822071db3df639017a1f57e846ecdcce0667f10"),
    "annie.vs-annie.p1.s-northknuckle-h.special.l":
        (43, "289992d55d9b8d2fd0c7702852e209c0a5877536e8d788ad6d10868df214aa8a"),
    "annie.vs-annie.p2.s-northknuckle-h.special.r":
        (43, "c25ff03042237783e8c96d7c3fc5eff615619edfcb03e1c2e5259d7f31355023"),
    "annie.vs-annie.p2.s-northknuckle-h.special.l":
        (43, "102c0787dae141940a368c72cc3aeabd8e39f235218753bca508ef4ff62bbbab"),
    "annie.vs-filia.p1.s-northknuckle-h.special.r":
        (44, "e27bcd48eba9b46b2f20898095325fa85584b67897a2521fb8442a2f4c75c441"),
    "annie.vs-filia.p1.s-northknuckle-h.special.l":
        (44, "4006a4e4ffe8cbf095855e1d3cd8f1054cee0ec70b37ace9492538105f33cbaa"),
    "annie.vs-filia.p2.s-northknuckle-h.special.r":
        (44, "e7c5722e5bb2a06e99950f17f60ec3cc22ddd53a9eb448e674b5f735950077a1"),
    "annie.vs-filia.p2.s-northknuckle-h.special.l":
        (44, "e633589cf16b3905ced6d20bff4145991bdfe7b90e6ebdc7f0f29835649ba988"),
    "annie.vs-annie.p1.s-northknuckle-h.release.r":
        (129, "b7dad0b7264c31e5b15c51870455266b418a9f21bed7e35f9c961df9a36a6bad"),
    "annie.vs-annie.p1.s-northknuckle-h.release.l":
        (128, "56718daeaa888b0e2debcecaaae513eaff988d3a9432baf454c90e337286c21f"),
    "annie.vs-annie.p2.s-northknuckle-h.release.r":
        (128, "fd367122c41b607607a248207d8add26ebde9e51283a4457f49a3e1dcec4a938"),
    "annie.vs-annie.p2.s-northknuckle-h.release.l":
        (129, "5ba3e5bade611da952d56e2fdfc2fe034507a904184a6ef0000be9b788ba2003"),
    "annie.vs-filia.p1.s-northknuckle-h.release.r":
        (129, "a27df2ef52b123d71d277998938ea5403045c1d00dc0efc72bb0ad517e12db54"),
    "annie.vs-filia.p1.s-northknuckle-h.release.l":
        (129, "ac2e18efda8e08d938b5d24f7712b0be4e3bff346ab918c07c78c69ed400372c"),
    "annie.vs-filia.p2.s-northknuckle-h.release.r":
        (129, "12e95a7eec5f2f5c37b7c992ddb216b008ea3e44411f4113511c5c79bad9e967"),
    "annie.vs-filia.p2.s-northknuckle-h.release.l":
        (129, "2ff2bb873b6b09da1ccaadb61b4269de1df4113389ce99e5ffaf6c69b20ff5b0"),
    "bigband.vs-bigband.p1.c-hp.close.r":
        (25, "e0189da2a0adf023f0a1dee5eb68387f9b5c27a03c4c43bce9cbda1c5c6a829a"),
    "bigband.vs-bigband.p1.c-hp.close.l":
        (25, "964b5f4bea9733f80685012e73ec9f3e215aec0280c268881edbe94a424d147f"),
    "bigband.vs-bigband.p2.c-hp.close.r":
        (25, "1fe0ae09cbbedf414744e2936d5b22bd8ad4c0076e500ffc03f964e4490260fe"),
    "bigband.vs-bigband.p2.c-hp.close.l":
        (25, "9bfa376e96b4c30556351c29735c72f85ae369753d9ea259dc8b239ba2ad5962"),
    "bigband.vs-filia.p1.c-hp.close.r":
        (25, "41f8c9dce869da0e3523f45b68ec2ccedbb67e93f07e5632fa3c4e321b544b12"),
    "bigband.vs-filia.p1.c-hp.close.l":
        (25, "172491fa9827027cae5b58007c9343213c727e71dc576d9021f72638d1048d94"),
    "bigband.vs-filia.p2.c-hp.close.r":
        (25, "187fec0847280be4b81e67fcf64dfc8d1f8fee70e5d3daea07bff7e4d54c1a4e"),
    "bigband.vs-filia.p2.c-hp.close.l":
        (25, "64d8fbc25819962c4d9e6dd9b4ddc66be57ed3528073d934065286ab01bd0d9b"),
    "bigband.vs-bigband.p1.c-mp-to-c-hp.cancel.r":
        (47, "3612afe7520873d4c394e6059efe2ba7cbdf38d6dc3964d9f14d8c72bd5f90f6"),
    "bigband.vs-bigband.p1.c-mp-to-c-hp.cancel.l":
        (47, "9c6b7fe7d96a15e526c261d82055a0822033be854094116496a2648803477fcf"),
    "bigband.vs-bigband.p2.c-mp-to-c-hp.cancel.r":
        (47, "464f7e4821638549480d06501954098d73ab79d7ab47ad1ecdd325aa1f9409d3"),
    "bigband.vs-bigband.p2.c-mp-to-c-hp.cancel.l":
        (47, "b8aec73bb470ab9af1971f5d377177fa356bef1828bd496e5c57d665a7c0e1d7"),
    "bigband.vs-filia.p1.c-mp-to-c-hp.cancel.r":
        (47, "992d40d368c1b3e22cc05df6aded04d4c09bf3f8682de2612fe84a27ebd4ae66"),
    "bigband.vs-filia.p1.c-mp-to-c-hp.cancel.l":
        (47, "ce6e07a35e15bd04adf7c1d325d6ee0072c0f2f0c2840d629d2dc103669363a1"),
    "bigband.vs-filia.p2.c-mp-to-c-hp.cancel.r":
        (47, "a3a0066d934314ab3bb97ed46f77e0edc0dd3dd0fed8ea62fdf9c17d2b3b31f5"),
    "bigband.vs-filia.p2.c-mp-to-c-hp.cancel.l":
        (47, "d868033aded9e4aba3a5c2625910cf00cb2be440be85438bc33f46bb60b5d32e"),
}


def check_contact_motion(case, prior, rows, report, old_bank, bank):
    """A ground-trip displacement is committed once, on the first frozen tick."""
    ident = case["id"]
    annie = case["character"] == "annie"
    if ident not in MOTION_ROWS:
        return "Unexpected contact motion case"
    if (report["reference_hashes"].get("roster_contact_motion.py") != MOTION_SOURCE
            or report["reference_key"] != runner.key(report["reference_hashes"])
            or bank != report["reference_key"] or old_bank == bank):
        return "Contact motion requires the new native bank and pinned adapter"
    tick, digest = MOTION_ROWS[ident]
    actor, victim = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    move, pause, amount = (207, 9, 120) if annie else (127, 40, 40)
    if (len(prior) != len(case["frames"]) or len(rows) != len(prior) or tick+pause > len(rows)
            or prior[:tick] != rows[:tick]):
        return "Contact motion timeline or earlier observations changed"
    contact = rows[tick-1]
    if (contact[actor+"move"] != move or contact[victim+"stop"] != pause or contact[victim+"y"]
            or contact[actor+"hits"] != rows[tick-2][actor+"hits"] + 1):
        return f"Missing ground trip before tick {tick}"
    for i in range(tick, tick+pause):
        if (prior[i][victim+"y"] or rows[i][victim+"stop"] != pause-1-(i-tick)
                or rows[i] != {**prior[i], victim+"y": amount}):
            return f"Unexpected frozen contact fields on tick {i}"
    if runner.key(rows) != digest:
        return "Different contact motion x86 observations"
    return None


WALL_SOURCE = "8830745bf650c7234ebbc04b40f4019b397a10e193e109ce1f63ec5e600ade54"
WALL_ROWS = {
    "marie.vs-marie.p1.air-grab.throw.r":
        "a92f35c7d1bf7c668bd31c710aea63f37089b21f7668e5f92f6e89ecc205517d",
    "marie.vs-marie.p1.air-grab.throw.l":
        "017358cc85eb8224d27b7c37ef2a90e944280500d194e0fe910cb6d6adcc2257",
    "marie.vs-marie.p2.air-grab.throw.r":
        "31a4656067ad10bb9bfe1a4239c40eac97f70d794021e74b69601c54593ddc53",
    "marie.vs-marie.p2.air-grab.throw.l":
        "fd932f2b666213bb47fe4d7af629375367294abf3064382799c6d376aec527eb",
    "marie.vs-filia.p1.air-grab.throw.r":
        "4c7b8ccf306b0503e9b69b484f34adf6b0af45c0094eb980791a119c242148f1",
    "marie.vs-filia.p1.air-grab.throw.l":
        "17b1a4111474a76f53731ded8947c108da237b216a5fedbc7c235b6932ba5f26",
    "marie.vs-filia.p2.air-grab.throw.r":
        "6186bccb479668dcd968ec9754957ae966b731b786696263c21f4fbefdaaea4b",
    "marie.vs-filia.p2.air-grab.throw.l":
        "3bd0524d11bc83e23481f349678359cc4fa59a1db5f0e76b36e950fc2fd3ea23",
}


def check_wall_impact(case, prior, rows, report, old_bank, bank):
    """Validate the eight Marie air throws whose wall correction reaches the next link."""
    ident = case["id"]
    if (ident not in WALL_ROWS or case["character"] != "marie" or case["intent"] != "throw"
            or case["category"] != "throw" or case["expected_move"] != 149 or case["primary_target"] != 147):
        return "Unexpected wall impact case"
    if (report["reference_hashes"].get("roster_wall_impact.py") != WALL_SOURCE
            or report["reference_key"] != runner.key(report["reference_hashes"])
            or bank != report["reference_key"] or old_bank == bank):
        return "Wall impact requires the new native bank and pinned adapter"
    victim = "p2_" if case["player"] == 1 else ""
    direction = 1 if case["facing_right"] == (case["player"] == 1) else -1
    tick, flight, trip, pose = (155, 320, 299, 658) if case["opponent"] == "marie" else (156, 293, 272, 757)
    if len(prior) != 177 or len(rows) != 177 or len(case["frames"]) != 177 or prior[:tick] != rows[:tick]:
        return "Wall impact timeline or earlier observations changed"
    before = prior[tick-1]
    if (before[victim+"move"] != flight or before[victim+"vx"] != 62*direction
            or before[victim+"stop"] or prior[tick][victim+"move"] != flight):
        return f"Missing wall approach before tick {tick}"
    # Impact loads a two-tick record and twenty ticks of stop. The frame
    # clock stays at two on the update that decrements the timer to zero.
    for i in range(tick, len(rows)):
        age = i-tick
        expected = dict(move=trip, pose=pose, record=1, ticks_left=2-int(age > 20),
                        stop=max(0, 20-age), vx=-2*direction, vy=0,
                        x=before[victim+"x"], y=before[victim+"y"])
        corrected = {victim+key: value for key, value in expected.items()}
        if rows[i] != {**prior[i], **corrected}:
            return f"Unexpected wall impact fields or timer on tick {i}"
    if runner.key(rows) != WALL_ROWS[ident]:
        return "Different wall impact x86 observations"
    return None


def laser_tick(case):
    first = 24 if case["expected_move"] != 164 else (36 if case["opponent"] == "robofortune" else 37)
    return first + (90 if ".release." in case["id"] else 0)


def check_laser_tags(case, prior, rows, report, old_bank, bank):
    """The beam uses its emitter's tags. No airborne case may change."""
    ident = case["id"]
    if ident not in LASER_ROWS or case["expected_move"] not in (162, 163, 164):
        return "Unexpected laser case"
    if (report["reference_hashes"].get("roster_laser_tags.py") != LASER_SOURCE
            or report["reference_key"] != runner.key(report["reference_hashes"])
            or bank != report["reference_key"] or old_bank == bank):
        return "Laser probe requires the new native bank and pinned adapter"
    mirror = case["opponent"] == "robofortune"
    tick = laser_tick(case)
    length = 252 if ".release." in ident else 162
    if len(prior) != length or len(rows) != length or prior[:tick] != rows[:tick]:
        return "Laser timeline or earlier observations changed"
    actor, victim = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    right = case["facing_right"] == (case["player"] == 1)
    light = case["expected_move"] == 162
    move, pose = ((238, 678) if light else (230, 662)) if mirror else ((217, 710) if light else (209, 694))
    life = 15250 if case["expected_move"] == 164 else 14850
    new = rows[tick]
    values = tuple(new[victim+key] for key in ("life", "stop", "move", "pose", "record", "ticks_left", "vx"))
    if (prior[tick][actor+"hits"] != 0 or prior[tick][victim+"life"] != 15500 or new[actor+"hits"] != 1
            or values != (life, 4, move, pose, 1, 1, 16 if right else -16)):
        return f"Unexpected first changed native fields on tick {tick}"
    if runner.key(rows) != LASER_ROWS[ident]:
        return "Different laser x86 observations"
    return None


def grading_hash(source):
    definitions = {f.name: ast.get_source_segment(source, f) for f in ast.parse(source).body
                   if isinstance(f, ast.FunctionDef)}
    return runner.key({name: definitions[name] for name in RULES})


def check_rules():
    if (grading_hash(Path(runner.__file__).read_text(encoding="utf-8")) != GRADING or
            runner.filia.digest(Path(runner.filia.__file__)) != FILIA or
            runner.filia.digest(ROOT / "scripts/filia_inventory.py") != INVENTORY):
        raise ValueError("Comparison, input validation or grading changed since Preview 9")


def check_tear_chain(case, prior, rows, report, old_bank, bank):
    """Only the eight Rapid L probes can replace their confirmed native suffixes."""
    ident = case["id"]
    if ident not in TEAR_ROWS:
        return "Unexpected tear-chain case"
    if (report["reference_hashes"].get("roster_tear_chain.py") != TEAR_SOURCE
            or report["reference_key"] != runner.key(report["reference_hashes"])
            or bank != report["reference_key"] or old_bank == bank):
        return "Tear-chain probe requires the new native bank and pinned adapter"
    if len(prior) != 279 or len(rows) != 279 or prior[:187] != rows[:187]:
        return "Tear-chain timeline or earlier observations changed"
    attacker, target = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    mirror = case["opponent"] == "parasoul"
    sign = 1 if case["facing_right"] == (case["player"] == 1) else -1
    expected = {attacker+"hits": (1, 2), target+"stop": (0, 8), target+"life": (15100, 14500),
                target+"move": (247, 246) if mirror else (214, 213),
                target+"pose": (772, 771) if mirror else (703, 702),
                target+"vx": (5 * sign, 13 * sign)}
    previous, updated = prior[187], rows[187]
    delta = {k: (previous.get(k), updated.get(k)) for k in previous.keys() | updated.keys()
             if previous.get(k) != updated.get(k)}
    if delta != expected:
        return "Unexpected first changed native fields on tick 187"
    if runner.key(rows) != TEAR_ROWS[ident]:
        return "Different tear-chain x86 observations"
    return None


def baseline(before, stops, slug):
    frozen, old = spawn.load(stops, slug, spawn.HOST)
    report, prior = spawn.load(before, slug, spawn.HOST)
    if list(prior) != list(old) or frozen["inputs_sha256"] != report["inputs_sha256"]:
        raise ValueError(f"{slug} Preview 9 and W24 inputs differ")
    targets = {k: spawn.request(slug, r.get("reason")) for k, (_, r) in old.items()}
    targets = {k: v for k, v in targets.items() if v is not None}
    pin = runner.key([report["inputs_sha256"], report["reference_key"], report["comparator_sha256"],
                      report["compared_fields"], report["results"],
                      sorted(spawn.cohort(*old[k]) for k in targets)])
    if pin != PINS[slug][0]:
        raise ValueError(f"{slug} no longer matches the Preview 9 baseline or W24 cohort")
    return report, prior, old, targets


def select(prior, targets, scope, pattern):
    """Take all requested configurations, followed by closure over meter controls."""
    requested = {k for k, (_, row) in prior.items() if pattern.search(k)
                 and (scope == "full" or k in targets and (scope == "targets" or row["status"] == "different"))}
    selected = set(requested)
    pending = list(selected)
    while pending:
        case, _ = prior[pending.pop()]
        if "control_id" in case:
            name = case["control_id"]
            if name not in prior:
                raise ValueError(f"Missing control {name} for {case['id']}")
            if name not in selected:
                selected.add(name)
                pending.append(name)
    return requested, {k: prior[k] for k in prior if k in selected}


def check_inputs(prior, selected, current):
    """Accept an exact filtered run or the same rows within a larger ordered run."""
    missing = selected.keys() - current.keys()
    if missing:
        raise ValueError(f"Missing {len(missing)} input(s) including {min(missing)}")
    if list(current) != [k for k in prior if k in current]:
        raise ValueError("Unknown or reordered inputs")
    for ident, (case, _) in current.items():
        if runner.key(case) != runner.key(prior[ident][0]):
            raise ValueError(f"Input, intent or setup changed for {ident}")


def trace_bytes(cache, result, item):
    bank = result["reference_bank"]
    if not re.fullmatch("[a-f0-9]{64}", bank):
        raise ValueError(f"Invalid reference bank for {result['id']}")
    return zlib.decompress((cache / bank / item).read_bytes())


def pin_traces(slug, cache, prior, old, targets):
    signature = hashlib.sha256()
    for k, (case, row) in prior.items():
        item = runner.key(case) + ".z"
        for entry in ([row, old[k][1]] if k in targets else [row]):
            signature.update(hashlib.sha256(trace_bytes(cache, entry, item)).digest())
    if signature.hexdigest() != PINS[slug][1]:
        raise ValueError(f"{slug} frozen x86 traces changed inside their original banks")


def validate_delta(case, old, new):
    """A cleared host difference and a successful intended outcome are separate facts."""
    issues = []
    if new.get("error") or new["status"] == "error":
        issues.append("Execution error")
    if "rollback" in new:
        issues.append("Rollback divergence")
    if old["status"] == "matched" and new["status"] != "matched":
        issues.append("Lost pass")
    if old["checked"] > new["checked"]:
        issues.append("Shorter original")
    if old["checked"] < new["checked"]:
        issues.append("Unapproved extension of a previous original")
    change = first_change(old, new)
    if change in ("Earlier", "New within prior frames"):
        issues.append("Mismatch on a previously equal tick")
    if old.get("first") and not new.get("first") and new["status"] != "matched":
        if not (new.get("outcome_error") or new.get("reason")):
            issues.append("Disappearing difference with no recorded outcome")
    if new.get("first"):
        first = new["first"]
        tick = first["tick"]
        if first.get("inputs") != case["frames"][max(0, tick-8):tick+1]:
            issues.append("Different input history at first mismatch")
        counts = new.get("differing_fields", {})
        if (not first["differences"] or not first["differences"].keys() <= counts.keys()
                or any(type(n) is not int or not 0 < n <= new["checked"] - tick for n in counts.values())):
            issues.append("Inconsistent field counts")
    elif new.get("differing_fields"):
        issues.append("Missing first mismatch")
    return issues


def check_original(case, earlier, current, w24, caches, selected_report, sources_changed,
                   approved=None, approved_weight=None, approved_laser=None, approved_release=None,
                   approved_motion=None, approved_wall=None):
    """Read changed evidence from disk. Identical rows already have a pinned before trace."""
    errors = []
    before_cache, after_cache = caches
    same_bank = (earlier["reference_bank"] == current["reference_bank"] and before_cache == after_cache)
    # Only a pass over a previously successful, bit-identical result can
    # reuse the frozen evidence directly. Re-evaluate all target outcomes.
    if ((sources_changed or not same_bank) and
            spawn.selected_bank(case, selected_report, after_cache) != current["reference_bank"]):
        errors.append("Stale original bank")
    revision = None
    if approved is not None and case["id"] in TEAR_ROWS:
        revision = check_tear_chain, approved
    if approved_weight is not None and case["id"] in WEIGHT_ROWS:
        revision = check_weight_facing, approved_weight
    if approved_laser is not None and case["id"] in LASER_ROWS:
        revision = check_laser_tags, approved_laser
    if approved_release is not None and case["id"] in RELEASE_ROWS:
        revision = check_release_stop, approved_release
    if approved_motion is not None and case["id"] in MOTION_ROWS:
        revision = check_contact_motion, approved_motion
    if approved_wall is not None and case["id"] in WALL_ROWS:
        revision = check_wall_impact, approved_wall
    if revision and same_bank:
        errors.append("Correction did not use a new native bank")
    if same_bank and earlier == current and earlier["status"] == "matched" and w24 is None:
        return errors
    rows = original(after_cache, case, current, errors)
    if not same_bank:
        old_rows = original(before_cache, case, earlier, errors)
        changed = prefix_change(old_rows, rows)
        if revision:
            verify, accepted = revision
            changed = verify(case, old_rows, rows, selected_report,
                             earlier["reference_bank"], current["reference_bank"])
            if not changed:
                accepted.add(case["id"])
        if changed:
            errors.append(changed)
    if w24 is not None:
        prefix = original(before_cache, case, w24, errors)
        changed = prefix_change(prefix, rows)
        if changed:
            errors.append("W24 " + changed)
        if len(rows) != len(case["frames"]) or current.get("reason") not in (None, CONTROL):
            errors.append("Incomplete spawned-object original")
    return errors


def side_fields(case, row):
    first = row.get("first")
    if not first:
        return ""
    second = case["player"] == 2
    return ", ".join(sorted(("owner." if field.startswith("p2_") == second else "opponent.")
                            + field.removeprefix("p2_") for field in first["differences"]))


def first_tick(row):
    return row["first"]["tick"] if row.get("first") else None

class Audit:
    def __init__(self, args):
        self.args = args
        self.host = runner.filia.digest(args.build / ("filia-trace" + runner.EXT))
        self.comparator = spawn.comparator()
        self.fighters = defaultdict(Counter)
        self.totals = Counter()
        self.transitions = Counter()
        self.first = Counter()
        self.errors = []
        self.changes = []
        self.outcomes = Counter()
        self.details = []
        self.revised = set()
        self.revised_weight = set()
        self.revised_laser = set()
        self.revised_release = set()
        self.revised_motion = set()
        self.revised_wall = set()
        self.pending = defaultdict(list)

    def record(self, case, prior, current, obj, prefix, problems):
        slug = case["character"]
        old, new = prior["status"], current["status"]
        stats = Counter(cases=1, checked=current["checked"], old_checked=prior["checked"],
                        previous=int(old == "matched"), matched=int(new == "matched"),
                        lost=int(old == "matched" and new != "matched"),
                        gained=int(old != "matched" and new == "matched"),
                        retained=int(old == new == "matched"), different=int(new == "different"),
                        unsupported=int(new == "unsupported"), unreached=int(new == "unreached"),
                        before_different=int(old == "different"),
                        rollback=int("rollback" in current))
        change = first_change(prior, current)
        if obj:
            self.transitions[old, new] += 1
            stats.update(targets=1, prefix=prefix, target_ticks=current["checked"],
                         target_matched=int(new == "matched"), target_different=int(new == "different"),
                         target_lost=stats["lost"], target_unsupported=stats["unsupported"],
                         target_unreached=stats["unreached"])
            if old == "different":
                stats.update(start=1, cleared=int(not current.get("first")),
                             fixed=int(new == "matched"), missed=int(new == "unreached"),
                             blocked=int(new == "unsupported"), open=int(new == "different"))
                if current.get("outcome_error"):
                    self.outcomes[current["outcome_error"]] += 1
                if new != "matched":
                    label = ".".join(case["id"].split(".")[3:-1])
                    self.pending[slug, label, new].append((case, current))
            if change:
                self.first[change] += 1
        if (change and change != "Unchanged") or old != new:
            self.changes.append((case["id"], old, new, change or "Grade changed",
                                 first_tick(prior), first_tick(current)))
        if problems:
            self.errors.append((case["id"], ", ".join(dict.fromkeys(problems))))
        if self.args.details:
            self.details.append(runner.encode(dict(id=case["id"], character=slug, intent=case["intent"],
                input_hash=runner.key(case), expected_move=case["expected_move"], child=obj,
                w24_ticks=prefix, before=old, after=new, checked=current["checked"],
                revised_original=any(case["id"] in group for group in
                                     (self.revised, self.revised_weight, self.revised_laser,
                                      self.revised_release, self.revised_motion, self.revised_wall)),
                before_tick=first_tick(prior), after_tick=first_tick(current), change=change,
                before_fields=side_fields(case, prior), after_fields=side_fields(case, current),
                outcome_error=current.get("outcome_error"), reason=current.get("reason"), errors=problems)))
        self.fighters[slug].update(stats)
        self.totals.update(stats)

    def add(self, slug, before, prior, old, targets, selected):
        args = self.args
        report, current = spawn.load(args.after, slug, self.host)
        check_inputs(prior, selected, current)
        paths = argparse.Namespace(exe=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe",
                                   data=ROOT / "runtime/data02", modules=ROOT / "output/native-compare-deps",
                                   fast=report["fast"])
        sources = runner.dependencies(paths, args.build / ("skullgirls-foit-dump" + runner.EXT), slug)
        stale = spawn.freshness(report, sources, self.comparator)
        if stale:
            raise ValueError(f"{slug} {', '.join(stale)}")
        if not set(before["compared_fields"]) <= set(report["compared_fields"]):
            raise ValueError(f"{slug} missing comparison fields")
        pin_traces(slug, args.cache, prior, old, targets)
        caches = args.cache, args.after_cache or args.cache
        for k, (case, previous) in selected.items():
            row = current[k][1]
            issues = validate_delta(case, previous, row)
            stop = old[k][1] if k in targets else None
            if not row.get("error"):
                issues.extend(check_original(case, previous, row, stop, caches, report,
                                             report["reference_key"] != before["reference_key"],
                                             self.revised if args.allow_tear_chain else None,
                                             self.revised_weight if args.allow_weight_facing else None,
                                             self.revised_laser if args.allow_laser_tags else None,
                                             self.revised_release if args.allow_release_stop else None,
                                             self.revised_motion if args.allow_contact_motion else None,
                                             self.revised_wall if args.allow_wall_impact else None))
            self.record(case, previous, row, targets.get(k), stop["checked"] if stop else 0, issues)

    def render(self, complete):
        t = self.totals
        lines = ["# Spawned-object regression audit", "",
                 f"Compared `{display(self.args.before)}` ({spawn.HOST[:8]}) with "
                 f"`{display(self.args.after)}` (`{self.host}`).", "",
                 ("Full roster audit." if complete else
                  "Filtered development audit. Cases outside this selection have no new result here."),
                 f"Checked {t['cases']:,} inputs and {t['checked']:,} measured ticks. "
                 f"Of {t['previous']:,} prior passes, {t['retained']:,} remained matched. "
                 f"Lost {t['lost']:,} passes and gained {t['gained']:,}. "
                 f"Found {t['rollback']:,} rollback differences.", "",
                 f"The selection includes {t['targets']:,} original W24 child stops with "
                 f"{t['prefix']:,} earlier ticks and {t['target_ticks']:,} current ticks. "
                 f"Of the {t['start']:,} Preview 9 differences, {t['fixed']:,} became matches, "
                 f"{t['missed']:,} became unreached, {t['blocked']:,} became unsupported and "
                 f"{t['open']:,} remain different.", "",
                 f"Evidence or regression findings on {len(self.errors):,} cases. "
                 "A cleared difference earns a match only when the original reached the intended outcome "
                 "and required controls also passed.", "",
                 "## Selected roster", "",
                 "| Fighter | Inputs | Prior passes | Passes | Lost | Different | Unsupported | Unreached |",
                 "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
        groups = [*self.fighters.items(), ("Total", t)]
        names = ("cases", "previous", "matched", "lost", "different", "unsupported", "unreached")
        lines.extend(spawn.table_row(name, counts, names) for name, counts in groups)
        lines += ["", "## W24 child stops", "",
                  "| Fighter | Inputs | Prior differences | Now matched from those | Still different from those "
                  "| All matched | All different | Lost passes |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
        names = ("targets", "start", "fixed", "open", "target_matched", "target_different", "target_lost")
        lines.extend(spawn.table_row(name, counts, names) for name, counts in groups)
        lines += ["", "| Preview 9 | Current | Inputs |", "| --- | --- | ---: |"]
        for (a, b), n in sorted(self.transitions.items()):
            lines.append(f"| {a} | {b} | {n:,} |")
        if self.revised:
            lines += ["", "### Corrected x86 tear contacts", "",
                      "Each listed Rapid L case preserved the full W24 prefix and Preview 9 ticks 0 through 186. "
                      "The native tear-chain fixture changed the last 92 ticks. The corrected hit counts reached "
                      "one at 176, two at 187 and three at 188. These are reference changes. "
                      "The comparison grades above still use the full input and independent host result.", "",
                      "| Input | Rechecked native ticks | Result |", "| --- | ---: | --- |"]
            for ident in sorted(self.revised):
                lines.append(f"| `{ident}` | 279 | Verified original suffix |")
        if self.revised_weight:
            lines += ["", "### Corrected x86 weight orientation", "",
                      "The immediate spawner supplies the facing direction for child 39. Its contact "
                      "changes the mirror from tick 420 and the Filia matchup from 422. All earlier ticks, "
                      "including the full W24 prefix, were identical. The old host discrepancy at 385 "
                      "predates this correction.", "", "| Input | First changed native tick | Changed ticks |",
                      "| --- | ---: | ---: |"]
            for ident in sorted(self.revised_weight):
                start = 420 if ".vs-peacock." in ident else 422
                lines.append(f"| `{ident}` | {start} | {631-start} |")
        if self.revised_laser:
            lines += ["", "### Corrected x86 laser categories", "",
                      f"Verified {len(self.revised_laser)} ground beam inputs against fresh native traces. "
                      "Light and medium first contact occurs at tick 24. Heavy makes contact at tick 36 in the "
                      "mirror or 37 against Filia. Release inputs shift those ticks by 90. The original "
                      "observations before each contact were unchanged. No airborne changes are permitted."]
        if self.revised_release:
            lines += ["", "### Corrected x86 throw release freeze", "",
                      f"Verified {len(self.revised_release)} Umbrella throw inputs against fresh native traces. "
                      "On tick 76 for a ground throw or 72 for an air throw, the victim's stop timer starts "
                      "at two instead of three. No other fields change in the first three ticks. The helper "
                      "reaches record 45 three ticks after release. Earlier observations and all throw controls "
                      "still require exact equality."]
        if self.revised_motion:
            lines += ["", "### Corrected x86 ground-trip motion", "",
                      f"Verified {len(self.revised_motion)} ground trips against fresh native traces. "
                      "The contact itself is unchanged. On the first frozen tick, the victim rises 120 units "
                      "after Annie’s heavy North Knuckle or 40 after Big Band’s crouching heavy punch. "
                      "Height is the only corrected field through the final frozen tick."]
        if self.revised_wall:
            lines += ["", "### Corrected x86 wall impact", "",
                      f"Verified {len(self.revised_wall)} Marie air throws against fresh native traces. "
                      "The wall transition starts on tick 155 in the mirror or 156 against Filia. "
                      "The victim remains at the clipped position as the stop timer counts from 20 to zero. "
                      "The record clock resumes on the following tick. All earlier observations are unchanged."]
        if self.first:
            lines += ["", "### First host differences in the child cohort", "",
                      "| Change | Inputs |", "| --- | ---: |"]
            lines.extend(f"| {k} | {v:,} |" for k, v in self.first.most_common())
        if self.outcomes:
            lines += ["", "### Missed original outcomes among earlier differences", "",
                      "| Outcome | Inputs |", "| --- | ---: |"]
            lines.extend(f"| {escape(k)} | {v:,} |" for k, v in self.outcomes.most_common())
        if self.pending:
            lines += ["", "## Open cases from the original discrepancies", "",
                      "Each row groups one command and result. The example is the earliest remaining "
                      "difference in that group. For missed actions and unsupported checks the example "
                      "gives the recorded reason. Player assignments and facings remain separate inputs.",
                      "", "| Command | Result | Cases | First tick | Example input | Fields or reason |",
                      "| --- | --- | ---: | ---: | --- | --- |"]
            for (slug, label, result), group in sorted(self.pending.items()):
                case, row = min(group, key=lambda pair: (
                    first_tick(pair[1]) if pair[1].get("first") else -1, pair[0]["id"]))
                tick = first_tick(row)
                reason = (side_fields(case, row) or row.get("reason") or row.get("outcome_error")
                          or row.get("error") or "See individual case")
                lines.append(f"| {slug} `{label}` | {result} | {len(group)} | "
                             f"{tick if tick is not None else '—'} | `{case['id']}` | {escape(reason)} |")
        if self.errors:
            lines += ["", "## Failed checks", "", "| Input | Problem |", "| --- | --- |"]
            lines.extend(f"| `{k}` | {escape(why)} |" for k, why in self.errors)
        if self.changes:
            lines += ["", "## Changed grades or first differences", "",
                      "| Input | Before | After | Change | Earlier tick | Current tick |",
                      "| --- | --- | --- | --- | ---: | ---: |"]
            for ident, a, b, change, old, new in self.changes:
                lines.append(f"| `{ident}` | {a} | {b} | {change} | {old if old is not None else '—'} "
                             f"| {new if new is not None else '—'} |")
        return "\n".join(lines) + "\n"


def run(args):
    pattern = re.compile(args.filter)
    audit = Audit(args) if args.after else None
    if audit:
        check_rules()
    cases = []
    requested = 0
    for name in CHARACTERS:
        if args.character and name not in args.character:
            continue
        before, prior, old, targets = baseline(args.before, args.stops, name)
        primary, rows = select(prior, targets, args.scope, pattern)
        if not rows:
            continue
        requested += len(primary)
        cases.extend(c for c, _ in rows.values())
        if audit:
            audit.add(name, before, prior, old, targets, rows)
            s = audit.fighters[name]
            print(f"{name} {s['matched']}/{s['cases']} matched, {s['lost']} lost passes, "
                  f"{s['target_different']}/{s['targets']} child cases still different", flush=True)
    if not cases:
        raise ValueError("No inputs matched")
    runner.validate(cases)
    if args.export:
        args.export.parent.mkdir(exist_ok=True, parents=True)
        runner.save(args.export, b"".join(runner.encode(c) + b"\n" for c in cases))
        print(f"Exported {requested:,} requested cases plus {len(cases) - requested:,} controls")
    if audit:
        complete = len(cases) == 19544
        if complete and any(audit.totals[k] != n for k, n in
                            {"previous": 14865, "before_different": 3806, "targets": 2872,
                             "start": 1332, "prefix": 168078, "old_checked": 3047496}.items()):
            raise ValueError("Preview 9 cohort totals changed")
        args.out.parent.mkdir(exist_ok=True, parents=True)
        runner.save(args.out, audit.render(complete).encode())
        if args.details:
            args.details.parent.mkdir(exist_ok=True, parents=True)
            runner.save(args.details, b"".join(row + b"\n" for row in audit.details))
        print(dict(audit.totals), len(audit.errors), "audit findings")
        if audit.errors:
            return 1
        if args.require_clean and audit.totals["target_different"]:
            return 2
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stops", type=Path, default=ROOT / "build/roster-full24")
    parser.add_argument("--before", type=Path, default=ROOT / "build/roster-spawns")
    parser.add_argument("--after", type=Path)
    parser.add_argument("--cache", type=Path, default=ROOT / "build/.roster-reference")
    parser.add_argument("--after-cache", type=Path)
    parser.add_argument("--build", type=Path, default=ROOT / "build/roster-w24")
    parser.add_argument("--scope", choices=SCOPES, default="full")
    parser.add_argument("--character", choices=CHARACTERS, action="append")
    parser.add_argument("--filter", default=".", help="Regular expression on case IDs before adding controls")
    parser.add_argument("--export", type=Path, help="Write selected input rows for compare-roster.py --cases")
    parser.add_argument("--out", type=Path, help="Write the Markdown audit")
    parser.add_argument("--details", type=Path, help="Optional JSONL with every selected input's evidence")
    parser.add_argument("--allow-tear-chain", action="store_true",
                        help="Require separately verified corrected native observations for Parasoul Rapid L")
    parser.add_argument("--allow-weight-facing", action="store_true",
                        help="Require separately verified Peacock heavy drop observations")
    parser.add_argument("--allow-laser-tags", action="store_true",
                        help="Require separately verified Robo-Fortune ground beam observations")
    parser.add_argument("--allow-release-stop", action="store_true",
                        help="Require separately verified Umbrella throw release observations")
    parser.add_argument("--allow-contact-motion", action="store_true",
                        help="Require separately verified ground-trip motion for Annie and Big Band")
    parser.add_argument("--allow-wall-impact", action="store_true",
                        help="Require separately verified wall impact observations for Marie air throws")
    parser.add_argument("--require-clean", action="store_true",
                        help="Return 2 if any selected child case still differs")
    args = parser.parse_args()
    if not (args.export or args.after):
        parser.error("Provide --export or --after")
    if bool(args.out) != bool(args.after) or (args.details or args.require_clean) and not args.after:
        parser.error("An audit requires both --after and --out")
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
