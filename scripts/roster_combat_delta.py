"""Offline host regression audit for the immutable W31 roster and its 3,367 open inputs."""

import argparse
from collections import Counter, defaultdict
import hashlib
from pathlib import Path
import re

from roster_build_delta import first_change
from roster_inventory import CHARACTERS, ROOT
from roster_reference_delta import CONTROL, GRADES, display, escape, original, runner
from roster_spawn_audit import comparator, freshness, load, table_row
from roster_spawn_regression import (check_inputs, check_rules, first_tick, select, side_fields,
                                     trace_bytes, validate_delta)


HOST = "b05a9b5a09c2cd068cfeaffdbabd6fdf78211c8d2518afb5393ea4703a7245a4"
COMPARATOR = "65da4bfb9e6b93b20d5101840008a598b524881146c42b5b811928e7113943da"
COUNTS = Counter(matched=16177, different=2190, unsupported=198, unreached=979)
TOTAL = sum(COUNTS.values())
TICKS = 3047496
# First digest covers input identity, reports and immutable grade evidence.
# Second digest covers the ordered uncompressed x86 traces, including stop reasons.
PINS = {
    "parasoul": ("12c6b4bc104c4c8abce0095b113a854350099d1e6ffbd92afda84cfc9687332a",
                 "9b7db4d8ced073515bb836149d4aef5e6175056a82a9bbd0c0d488761085d2f5"),
    "peacock": ("914d6cc057bc58e592aeec7c91968551b660c3c7c7be6125bf701ab6cc9c4d35",
                "5e7e048ca35c3701185f965594c900a99188d9be1e862f60da0262e823fafb7f"),
    "umbrella": ("f7d741b0abeb39c4ed8f12a635b7db0e2e429c17dacb2fdc984c012f186f9d2a",
                 "7ed01905ddff082e64c6ab4817a55061b84260275de0f7edce3786f7a0c0979b"),
    "cerebella": ("703119859bcb28703e4cf330d20234e55d5c41d5b7e339dc185f8c13299fc7bb",
                  "4a976507a3868a0e8e3b2a194e68ba3fcaaac8f285b9efef72e79238a38f2ab2"),
    "msfortune": ("1bd1f9f36b888c10335bac5596f532ebce2e03bc1b8c5258e8a6fd4d2ff9f5b4",
                  "c610fa01eb66305ae4a638de13de181bdda64c0376e85d4f27d3f6985fb6752d"),
    "painwheel": ("466875287c02d7e98e54ed05852f98ea85c49462949b87222db6bcf7e8d58907",
                  "e8adad2461c13aabd2002604efa62c1d3061dc4f48cdbe8af803d76575b3e9cc"),
    "valentine": ("204c6d49701f328b418d18dae2cc881384761362d3e9d434c7ca9c55e71ea5af",
                  "06a4a6a11a19353b747034997d1774f2473b1e2a555871d5275ae22d7c17aed2"),
    "double": ("aedd62c0f6c65f365761aba74aa5944fa18cff183de8e5f40de9652b7f24393d",
               "6a13ad832aadaff07b2958cc33d254248dc117e03fc3f51f13a6e5ad513ddd83"),
    "squigly": ("998725624e5cb760507b341bbf0ed0dbd4ab65fa309bd44ac27e59bf50b724ea",
                "2457b7214e3ab9150e19fdda9732828a41f3b00b2e9b472a89d16ecc6e88ab87"),
    "bigband": ("02c8e028db0b30fd2bddbf2a19ddc54f47909785f7729e8e82684fa310385680",
                "a06b9f556f8348940522ad434dbe5000cb35cba90679fe7d0749f1b874fe55ed"),
    "fukua": ("8f5482edbae5f0fcdfd91dcdc5726a87da8e17566338cbc237db04981968d943",
              "3c0c09898809f1b78ef4ec7077b56f932225682ebb0e1162b84e1a765826bfcd"),
    "eliza": ("13b9bf183a955ace52456d737864b440a2dac4d0fe26799db810f02fdb6dde7b",
              "911bd7c6cd7797302325fb19ada568026fd84c3b61d808a2bc61abc77aaf2651"),
    "beowulf": ("ed1bf2fb57fd80e16378bfd62c8915b1991edba283f81d107c1e6fbb10ba0257",
                "98aed320ed799dd14fe1075cb5fcb56ce8c0bca33da2b624aac086aae028c2cc"),
    "robofortune": ("f1f981ab886bdc67a09b6cec9105c50747ea51fc73339da184add12ca202e494",
                    "341c4404006974b5b9e31e80065e132f54d82986f4a13f0d20ab1f493b0e2b88"),
    "annie": ("b6f37faa10c1973c96d0b9cacf38421fb329ca75b8d90044b21644efe92e5be9",
              "87e20ddbccb0abad04cbf70eb9fa770f2c30f68bd9249ad234c00e1c911cdaed"),
    "blackdahlia": ("9860baa657f7cc9ce02fa3bf890ee14226cbf0da837d7e7f2203878b53dadb1c",
                    "dfbcd4757b8a2d7ba4161d52818139500da0749dc0d8166ddbb0bf29b83ae095"),
    "marie": ("ac41f2766b388c85c3b593b9cffe80752e3e11ad43da58c5c47b60285cf4d510",
              "09f18ecdf66e07fb11f7bc3c270a557f610a348caa82ea5b466f5e6cdca3b618"),
}


def inventory_hash(report):
    return runner.key({k: report[k] for k in ("inputs_sha256", "simulator_sha256", "reference_key",
                                               "comparator_sha256", "compared_fields", "fast", "results")})


def originals_hash(cache, prior):
    digest = hashlib.sha256()
    for case, result in prior.values():
        raw = trace_bytes(cache, result, runner.key(case) + ".z")
        digest.update(hashlib.sha256(raw).digest())
    return digest.hexdigest()


def baseline(folder, slug):
    report, prior = load(folder, slug, HOST)
    if report["comparator_sha256"] != COMPARATOR or inventory_hash(report) != PINS[slug][0]:
        raise ValueError(f"{slug} does not match the frozen W31 inputs, grades and original identities")
    return report, prior


def targets(prior, scope, pattern, categories=None):
    """Select by the baseline grade and retain every positive control in original order."""
    scope = {"targets": "open", "differences": "different"}.get(scope, scope)
    wanted = {k for k, (case, row) in prior.items()
              if (not categories or case["category"] in categories) and
              (scope == "full" or scope == row["status"] or scope == "open" and row["status"] != "matched")}
    return select(prior, wanted, "targets", pattern)


POINT_SOURCE = "6b064b6f694184c38125d12fe7460e42d9de5a65795037ddff6fb14a61959057"
POINT_GROUP = frozenset(("peacock", "painwheel", "marie", "valentine"))
# Independent unlinked-point probes. Pin release tick, original timer, then
# every field in the entire corrected replay, including the recovery.
POINT_ROWS = {
    "peacock.vs-peacock.p1.forward-grab.throw.r":
        (105, 9, "4c4c1a785787082f68b0c16d4bac0ffc1ef91dcb0c64db4def97f3e80de284dc"),
    "peacock.vs-peacock.p1.forward-grab.throw.l":
        (105, 9, "7ff9b9c402bb80e806227ce7e6cf01b41f6ef332e33c256a1dd37d445be41599"),
    "peacock.vs-peacock.p2.forward-grab.throw.r":
        (105, 9, "172642e2a36653025674ccd0c742d37f112d4cb57b80c9a78e97fc9799139e0d"),
    "peacock.vs-peacock.p2.forward-grab.throw.l":
        (105, 9, "052c2feb9132e8fad81e5cf07e51350d0c217e67d46cb6d90ca6a8d51c100617"),
    "peacock.vs-filia.p1.forward-grab.throw.r":
        (105, 9, "ef99b64f027ba097a49b49896cadd3f7f00e2c01769de9a29f7a92456498e526"),
    "peacock.vs-filia.p1.forward-grab.throw.l":
        (105, 9, "e4b9f3db661aea6459ca65c3fc4a084ad60d564704ba2c9056e74da4041b4c9a"),
    "peacock.vs-filia.p2.forward-grab.throw.r":
        (105, 9, "78b8f3844c00306d343fdd8931ecac295758935f2cabbbf1ca1e65dce86685dc"),
    "peacock.vs-filia.p2.forward-grab.throw.l":
        (105, 9, "98966b47ff131d0eee6f71a5b963fe4cef699fd6f660d0576d052d53399753af"),
    "peacock.vs-peacock.p1.back-grab.throw.r":
        (105, 9, "d44d40a9811f988cd0dd016400efdbbe0d538b7ea7bfb8142b7c07b75499ef05"),
    "peacock.vs-peacock.p1.back-grab.throw.l":
        (105, 9, "b3f3814506e9067289e0f2ff6cb339da516cb8f148eedf45eca522338eb70f5d"),
    "peacock.vs-peacock.p2.back-grab.throw.r":
        (105, 9, "f8bf775823f6a1ac3e3c3f17f48868c7d40c14386dafdb649eb2bba40085071d"),
    "peacock.vs-peacock.p2.back-grab.throw.l":
        (105, 9, "fd1a08ca9a1b11116b3d0f7dd1eedb10ccf006952055e54815112381d47ae193"),
    "peacock.vs-filia.p1.back-grab.throw.r":
        (105, 9, "b05f89c62afd699a4196dd2be1d647f6fcaf3007576e0445625639fcc5afbfbc"),
    "peacock.vs-filia.p1.back-grab.throw.l":
        (105, 9, "7dad2e634c8893a0e54bb007470d9c9a48603dbe714d71698bbdd20afa009e58"),
    "peacock.vs-filia.p2.back-grab.throw.r":
        (105, 9, "f169fd1e7fea2051cbd1ce0f31ebc5ffddc4abef78a7691ed87bc4e5d1965a29"),
    "peacock.vs-filia.p2.back-grab.throw.l":
        (105, 9, "4fb50bb8c0a8dc520182db99025c06d4de5baf23f5381cadae28efd2691cb044"),
    "painwheel.vs-painwheel.p1.forward-grab.throw.r":
        (61, 9, "1eaa0ee998b9b01afa455ee8d3777fed870b34ab1673b3ffd528ad163e9d9e09"),
    "painwheel.vs-painwheel.p1.forward-grab.throw.l":
        (61, 9, "370a21b606456a899fea5505a9059f853f20a631146f2b12cece4e975980e880"),
    "painwheel.vs-painwheel.p2.forward-grab.throw.r":
        (61, 9, "acea0007f1420f37357586c7f56c28de6e835f2654b3644a9c13b3c4f806d25e"),
    "painwheel.vs-painwheel.p2.forward-grab.throw.l":
        (61, 9, "6c1e39b046a0879a37a9b4fd7aa035e1ec786554656dac210866e43e7125e019"),
    "painwheel.vs-filia.p1.forward-grab.throw.r":
        (61, 9, "95e94545e665e09fb052727d991c47e8d54dd5f59f605577c1162fa2ce27631a"),
    "painwheel.vs-filia.p1.forward-grab.throw.l":
        (61, 9, "257540dc21b303afa06b17f1a3a750d1a6b651a699ea9a65d67876393f9db212"),
    "painwheel.vs-filia.p2.forward-grab.throw.r":
        (61, 9, "4f48b20f7d8d1fe026edf9eae5f4b3d6b0b3a4cef0a274acbdda2beeee6114ea"),
    "painwheel.vs-filia.p2.forward-grab.throw.l":
        (61, 9, "4369ba594d85a5b28d4500e2f141e2db4b18d6b752f12843bd537869e6dfe06f"),
    "painwheel.vs-painwheel.p1.back-grab.throw.r":
        (59, 9, "63e8c65afc53fd18753ebcf04dd16f759ce31473d4e3ea643d4759dd53244740"),
    "painwheel.vs-painwheel.p1.back-grab.throw.l":
        (59, 9, "6baf3d66237db51a9febc0c795c419d2354ea8d395e873bb0d5b40907d970276"),
    "painwheel.vs-painwheel.p2.back-grab.throw.r":
        (59, 9, "d28873e38c5f12f81c0296f4fbb0a8bce0e64550d6ed3f3f3367d6755744ab4e"),
    "painwheel.vs-painwheel.p2.back-grab.throw.l":
        (59, 9, "e0cb34803836c7bea8b2ffa2f174db61d35f696fc4cdf867805d96dbd064194a"),
    "painwheel.vs-filia.p1.back-grab.throw.r":
        (59, 9, "902da0b284e8b7203a72e116f808bd9d2a56bebce04a4d5fd9a5e3dd991dc960"),
    "painwheel.vs-filia.p1.back-grab.throw.l":
        (59, 9, "b3939e344250ab852ff48f0153c437dc3845c747dde4a27ca7f3efe3b15b0690"),
    "painwheel.vs-filia.p2.back-grab.throw.r":
        (59, 9, "993740d350f99d88d665df2c4f4ee34f33cd5d4f1245a634f09544c26e1e93cb"),
    "painwheel.vs-filia.p2.back-grab.throw.l":
        (59, 9, "0714c6593970c58f49294e1494fcfd9bd18dd719f29322a499321723b782c17b"),
    "painwheel.vs-painwheel.p1.air-grab.throw.r":
        (51, 9, "08ff435112ec5691d06ab374c406c940575ca8fcc516ff5fa5fdbb4afa95f478"),
    "painwheel.vs-painwheel.p1.air-grab.throw.l":
        (51, 9, "720654c5dfb7ffb4668d55790bb7c7d811566885eef48a658f110750b1c7f850"),
    "painwheel.vs-painwheel.p2.air-grab.throw.r":
        (51, 9, "a265bead2f75c578e3ca1028ec07bc0b4997fefdb82c76a3e95873aaf656c392"),
    "painwheel.vs-painwheel.p2.air-grab.throw.l":
        (51, 9, "d8ac1516620b1a69ec1a7bdad47e5d453e35e9701a752e15f904f4afa49d34fd"),
    "painwheel.vs-filia.p1.air-grab.throw.r":
        (51, 9, "23507d0aec2ed0b93d9fc77bc0a3e3ab8903781354f130b15007ad92fab32930"),
    "painwheel.vs-filia.p1.air-grab.throw.l":
        (51, 9, "d54489619ed01dc75feab6c89f25a9223a1242a190d51acf319b8fca7d06c1fa"),
    "painwheel.vs-filia.p2.air-grab.throw.r":
        (51, 9, "fd5d4a93e350f98114d23d0054c6b3f02e2bf4864edcf1db05d039a4585a5ca6"),
    "painwheel.vs-filia.p2.air-grab.throw.l":
        (51, 9, "6e140f3460bbe9466116f78840788f324e33a58dc8887039b369770727f7cfab"),
    "painwheel.vs-painwheel.p1.back-grab-reverse.contact.r":
        (59, 9, "63e8c65afc53fd18753ebcf04dd16f759ce31473d4e3ea643d4759dd53244740"),
    "painwheel.vs-painwheel.p1.back-grab-reverse.contact.l":
        (59, 9, "6baf3d66237db51a9febc0c795c419d2354ea8d395e873bb0d5b40907d970276"),
    "painwheel.vs-painwheel.p2.back-grab-reverse.contact.r":
        (59, 9, "d28873e38c5f12f81c0296f4fbb0a8bce0e64550d6ed3f3f3367d6755744ab4e"),
    "painwheel.vs-painwheel.p2.back-grab-reverse.contact.l":
        (59, 9, "e0cb34803836c7bea8b2ffa2f174db61d35f696fc4cdf867805d96dbd064194a"),
    "painwheel.vs-filia.p1.back-grab-reverse.contact.r":
        (59, 9, "902da0b284e8b7203a72e116f808bd9d2a56bebce04a4d5fd9a5e3dd991dc960"),
    "painwheel.vs-filia.p1.back-grab-reverse.contact.l":
        (59, 9, "b3939e344250ab852ff48f0153c437dc3845c747dde4a27ca7f3efe3b15b0690"),
    "painwheel.vs-filia.p2.back-grab-reverse.contact.r":
        (59, 9, "993740d350f99d88d665df2c4f4ee34f33cd5d4f1245a634f09544c26e1e93cb"),
    "painwheel.vs-filia.p2.back-grab-reverse.contact.l":
        (59, 9, "0714c6593970c58f49294e1494fcfd9bd18dd719f29322a499321723b782c17b"),
    "marie.vs-marie.p1.forward-grab.throw.r":
        (75, 3, "3289a60b29c4867c5ffe073b2f1b869735db334d809863d1a64238e8fa7ada7c"),
    "marie.vs-marie.p1.forward-grab.throw.l":
        (75, 3, "8b560527ee51c84c9fef286ddb1426187901acceac62b99f9a4095602d85d0d9"),
    "marie.vs-marie.p2.forward-grab.throw.r":
        (75, 3, "51493566fce95e9152b6b5f7269b22e6daf0b1527eeff0565388b58fe8caa2af"),
    "marie.vs-marie.p2.forward-grab.throw.l":
        (75, 3, "775542a01ed49441e30c5e19cbd4e65c281b17464fdc2ad69943c7577328d315"),
    "marie.vs-filia.p1.forward-grab.throw.r":
        (75, 3, "0a421b992dbfc514ae1bbbc70a77ee4ec2b0837efe8b2895ec32fac277a50e39"),
    "marie.vs-filia.p1.forward-grab.throw.l":
        (75, 3, "4c9e5d2703b76babbd70a7c94cb5083642d6140a4267452fee84c19a9a2393d0"),
    "marie.vs-filia.p2.forward-grab.throw.r":
        (75, 3, "e258086420a17bd0d5980b6c0deca391c80935f5bfcb33e15db40365adb90f7b"),
    "marie.vs-filia.p2.forward-grab.throw.l":
        (75, 3, "5dce095212a43723d3d7aad95d8a25b471309be3ef3a0faec8615f944997ba10"),
    "marie.vs-marie.p1.back-grab.throw.r":
        (75, 3, "dc0157fd7d6cb1291e81447a2fcb2149b60f815bd13ad99772b2d7a7f416b0c6"),
    "marie.vs-marie.p1.back-grab.throw.l":
        (75, 3, "89cd801adabedbc3516c36693be4d8987c0eede323ea47ebe49b4a776e3bc746"),
    "marie.vs-marie.p2.back-grab.throw.r":
        (75, 3, "ca1f72915c71616b8fe8e49e16cb38bd2cb25ae9e7d0a62f7795cf6333e60b0f"),
    "marie.vs-marie.p2.back-grab.throw.l":
        (75, 3, "fcdaa7827d4b8f42a1f5391e9bbe6ea48f58545d0430c5e4f6291d7286cf46d3"),
    "marie.vs-filia.p1.back-grab.throw.r":
        (75, 3, "2eecb50fe774b09e25f4ca7f6140a55b1ee4f67e15a8f150356f4d0197501184"),
    "marie.vs-filia.p1.back-grab.throw.l":
        (75, 3, "d5bb5521b4fd5f94d423aa7a129bc158772cd3f2258d82c4f2b47378e26b02ec"),
    "marie.vs-filia.p2.back-grab.throw.r":
        (75, 3, "d34d7f3f53dcef11646db4b9d9bdfda2689cd112905fcbda4f4904cb5e5acda0"),
    "marie.vs-filia.p2.back-grab.throw.l":
        (75, 3, "4f2ed497817b567ee609603e443316d6efc6cc51e03a3bc7bad293cd47f0e041"),
    "valentine.vs-valentine.p1.air-grab.throw.r":
        (147, 13, "6bc2a73a3a36586b569374b3ac97ddc049b964c6c283af15f833873b0d36f20c"),
    "valentine.vs-valentine.p1.air-grab.throw.l":
        (147, 13, "9fb6839bd622705136e762a305fa33818a0638466a1b2a205fab0c4eecd939f0"),
    "valentine.vs-valentine.p2.air-grab.throw.r":
        (147, 13, "3b0b1fe62126a38eb830c703a0bc4e3ca5bcd08023404dda6e8b88fcfd0a4650"),
    "valentine.vs-valentine.p2.air-grab.throw.l":
        (147, 13, "d051427134901c23cd497e261b35bdcf2cebe4f7fd2fdc11756c10afa9de52fa"),
    "valentine.vs-filia.p1.air-grab.throw.r":
        (147, 13, "8d69b0469288f3e94b90573d282c83220d977849a3a5312b33dc04c9ae7f27af"),
    "valentine.vs-filia.p1.air-grab.throw.l":
        (147, 13, "f8b4e007b433298a7907d9da9cd5d47947bf5e6f5cb6dc6bfeabcd859af856fe"),
    "valentine.vs-filia.p2.air-grab.throw.r":
        (147, 13, "a08b9f0a6fd359019d98269df254af7235eb8dfe9279fd890d15a36f514aeb41"),
    "valentine.vs-filia.p2.air-grab.throw.l":
        (147, 13, "f0c0220900c9806e75dcd46dff3e778b8c5b1d0ba7058f9754c083573dc63764"),
}


def release_check(case, before, after):
    ident = case["id"]
    if ident not in POINT_ROWS or case["intent"] != "throw" or case["character"] not in POINT_GROUP:
        return "Unexpected point release"
    tick, stop, digest = POINT_ROWS[ident]
    if (len(before) != len(case["frames"]) or len(after) != len(before) or len(after) <= tick+stop
            or before[:tick] != after[:tick]):
        return "Release timeline or earlier observations changed"
    actor, victim = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    if not before[tick-1][actor+"holding"] or before[tick][actor+"holding"]:
        return f"No release on tick {tick}"
    key = victim+"stop"
    # Valentine receives a replacement stop on the next tick. All later
    # observations are identical. The other victims count down to zero.
    replaced = case["character"] == "valentine"
    for i in range(1 if replaced else stop):
        row = before[tick+i]
        if row[key] != stop-i or after[tick+i] != {**row, key: stop-i-1}:
            return f"Unexpected release timer or fields on tick {tick+i}"
    replacement = 9 if case["player"] == 1 else 10
    if replaced and (after[tick+1][key] != replacement or after[tick+1:] != before[tick+1:]):
        return "Unexpected replacement stop after air throw"
    if runner.key(after) != digest:
        return "Different point release observations"
    return None


def verify_reports(before, current, sources, checker, allow_release):
    """Require the installed native dependencies and only reviewed changes to W31."""
    stale = freshness(current, sources, checker)
    if stale:
        raise ValueError(", ".join(stale))
    expected = dict(before["reference_hashes"])
    if allow_release:
        expected["roster_point_release.py"] = POINT_SOURCE
    if (current["reference_hashes"] != expected or current["reference_key"] != runner.key(expected)
            or current["fast"] != before["fast"] or current["compared_fields"] != before["compared_fields"]):
        raise ValueError("W31 reference dependencies, replay mode or comparison fields changed")


def physical_stop(row):
    # A failed control is a comparison result, not an x86 replay stop.
    reason = row.get("reason")
    return None if reason == CONTROL else reason


def verify_row(case, old, new, caches, reference_key, allow_release=False):
    """Keep the original evidence fixed, even when the host reaches a later discrepancy."""
    problems = validate_delta(case, old, new)
    before, after = caches
    same = old["reference_bank"] == new["reference_bank"]
    revised = allow_release and case["id"] in POINT_ROWS
    probe = False
    item = runner.key(case) + ".z"
    if allow_release:
        # Independently select the control set. All attempts and previous
        # captures require a fresh bank, even if their traces stay identical.
        prior, _ = runner.read_trace(before / old["reference_bank"] / item)
        probe = (not prior or case["category"] == "throw" or
                 any(row["holding"] or row["p2_holding"] for row in prior))
    if (probe or revised or not same) and new["reference_bank"] != reference_key:
        problems.append("Unexpected or stale original bank")
    if revised and same:
        problems.append("Release probe did not use a new bank")
    for field in ("reference_moves", "reference_reached", "hits", "blocked", "outcome_error"):
        if old.get(field) != new.get(field):
            problems.append(f"Original {field} changed")
    if physical_stop(old) != physical_stop(new):
        problems.append("Original reason changed")
    if not revised and (not same or before != after):
        # --fresh may copy a trace to the current reference key. It must
        # still contain every W31 observation and the same stop reason.
        if trace_bytes(before, old, item) != trace_bytes(after, new, item):
            problems.append("Original trace or stop changed")
    if not new.get("error") and (new != old or revised):
        rows = original(after, case, new, problems)
        if revised:
            issue = release_check(case, prior, rows)
            if issue:
                problems.append(issue)
        if new.get("first"):
            first = new["first"]
            if (first["recomp"].get("tick") != first["tick"]
                    or set(new["differing_fields"]) - first["original"].keys()):
                problems.append("Inconsistent divergent frame")
        elif new["checked"] == len(case["frames"]) and new.get("observed_moves") != new["reference_moves"]:
            problems.append("Different move sets without a recorded mismatch")
    return list(dict.fromkeys(problems)), probe, revised


def change_kind(old, new):
    if old["status"] == "matched" and new["status"] != "matched":
        return "Lost pass"
    if old["status"] != "matched" and new["status"] == "matched":
        return "Control restored" if old.get("reason") == CONTROL else "Host match"
    if old.get("first") and not new.get("first") and new["status"] in ("unreached", "unsupported"):
        return "Exposed " + new["status"]
    if not old.get("first") and new.get("first"):
        return "New difference"
    return first_change(old, new) or ("Grade changed" if old["status"] != new["status"] else "Unchanged")


def mismatch(row):
    first = row.get("first", {})
    return dict(tick=first.get("tick"), fields=first.get("differences", {}),
                counts=row.get("differing_fields", {}))


class Audit:
    def __init__(self, args):
        self.args = args
        self.host = runner.filia.digest(args.build / ("filia-trace" + runner.EXT))
        self.checker = comparator()
        self.fighters = defaultdict(Counter)
        self.prior = Counter()
        self.totals = Counter()
        self.matrix = Counter()
        self.first = Counter()
        self.changes = []
        self.failures = []
        self.details = []

    def record(self, case, old, new, primary, problems, probe=False, revised=False):
        ident, slug = case["id"], case["character"]
        a, b = old["status"], new["status"]
        change = change_kind(old, new)
        if revised and change == "Host match":
            change = "Match with revised original"
        first = first_change(old, new)
        stats = Counter(cases=1, requested=int(primary), checked=new["checked"], old_checked=old["checked"],
                        controls=int(probe and not revised), revised=int(revised),
                        revised_gain=int(revised and b == "matched"), previous=int(a == "matched"), matched=int(b == "matched"),
                        retained=int(a == b == "matched"), lost=int(a == "matched" and b != "matched"),
                        targets=int(a != "matched"), gained=int(a != "matched" and b == "matched"),
                        different=int(b == "different"), unsupported=int(b == "unsupported"),
                        unreached=int(b == "unreached"), error=int(b == "error"),
                        rollback=int("rollback" in new), earlier=int(first == "Earlier"),
                        exposed=int(change.startswith("Exposed ")),
                        new_difference=int(not old.get("first") and bool(new.get("first"))))
        self.prior[a] += 1
        self.matrix[a, b] += 1
        if first:
            self.first[first] += 1
        if change != "Unchanged":
            self.changes.append((ident, change, first_tick(old), first_tick(new),
                                 side_fields(case, old), side_fields(case, new)))
        if problems:
            self.failures.append((ident, ", ".join(problems)))
        if self.args.details:
            self.details.append(runner.encode(dict(id=ident, character=slug, primary=primary,
                revised_original=revised, release_control=probe and not revised,
                category=case["category"], input_hash=runner.key(case), intent=case["intent"],
                expected_move=case["expected_move"], control_id=case.get("control_id"),
                before_bank=old["reference_bank"], after_bank=new["reference_bank"],
                checked=new["checked"], before=a, after=b, change=change, first_change=first,
                before_first=mismatch(old), after_first=mismatch(new), before_reason=old.get("reason"),
                after_reason=new.get("reason"), outcome_error=new.get("outcome_error"),
                rollback=new.get("rollback"), errors=problems)))
        self.totals.update(stats)
        self.fighters[slug].update(stats)

    def add(self, slug, report, prior, requested, selected):
        args = self.args
        fresh, current = load(args.after, slug, self.host)
        check_inputs(prior, selected, current)
        sources = runner.dependencies(args, args.build / ("skullgirls-foit-dump" + runner.EXT), slug)
        allow_release = args.allow_point_release and slug in POINT_GROUP
        verify_reports(report, fresh, sources, self.checker, allow_release)
        if originals_hash(args.cache, prior) != PINS[slug][1]:
            raise ValueError(f"{slug} W31 original bank content changed")
        caches = args.cache, args.after_cache or args.cache
        for ident, (case, old) in selected.items():
            new = current[ident][1]
            problems, probe, revised = verify_row(case, old, new, caches, fresh["reference_key"], allow_release)
            self.record(case, old, new, ident in requested, problems, probe, revised)
        s = self.fighters[slug]
        print(f"{slug} {s['matched']}/{s['cases']} matched, {s['gained']} new, {s['lost']} lost, "
              f"{s['earlier']} earlier differences, {s['rollback']} rollback differences", flush=True)

    def render(self):
        t = self.totals
        full = t["cases"] == TOTAL
        lines = ["# Combat regression audit against W31", "",
                 f"Compared `{display(self.args.before)}` (`{HOST[:8]}`) with "
                 f"`{display(self.args.after)}` (`{self.host}`).", "",
                 ("Full roster audit." if full else
                  "Filtered audit. Counts include required controls. Unselected inputs received no new grade here."),
                 f"Checked {t['cases']:,} inputs over {t['checked']:,} original ticks. "
                 f"The selection included {t['requested']:,} requested inputs and "
                 f"{t['cases']-t['requested']:,} additional controls.", "",
                 f"Of {t['targets']:,} previously open inputs, {t['gained']:,} now match and "
                 f"{t['targets']-t['gained']:,} remain open. Retained {t['retained']:,} of "
                 f"{t['previous']:,} prior passes. Lost {t['lost']:,} passes.", "",
                 f"Recorded {t['rollback']:,} rollback differences, {t['earlier']:,} earlier first differences, "
                 f"{t['new_difference']:,} new differences and {t['exposed']:,} earlier differences that "
                 "cleared but exposed an unsupported or missed outcome.", "",
                 f"Audit findings total {len(self.failures):,}. A cleared difference earns a pass only "
                 "when the original outcome and all required controls also succeed."]
        if t["revised"] or t["controls"]:
            lines += ["", "## Original point releases", "",
                      f"Selected {t['revised']:,} corrected releases and {t['controls']:,} unchanged "
                      f"capture controls. Of the new passes, {t['revised_gain']:,} use corrected original "
                      "evidence and cannot be attributed to host changes alone. The correction advances the "
                      "victim's timer once on unlink. Every earlier observation and each complete corrected "
                      "trace must agree with the independent original probe."]
        lines += ["", "## Grade transitions", "",
                  "| W31 | Inputs | Matched | Different | Unsupported | Unreached | Error |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for a in GRADES:
            if self.prior[a]:
                counts = Counter({b: self.matrix[a, b] for b in GRADES})
                counts["cases"] = self.prior[a]
                lines.append(table_row(a, counts, ("cases", *GRADES)))
        lines += [table_row("Total", t, ("cases", *GRADES)), "", "## Fighters", "",
                  "| Fighter | Inputs | Previously open | Gained | Lost | Matched | Different | Unsupported | Unreached | Earlier | Rollback |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
        columns = ("cases", "targets", "gained", "lost", "matched", "different",
                   "unsupported", "unreached", "earlier", "rollback")
        lines.extend(table_row(name, counts, columns)
                     for name, counts in [*self.fighters.items(), ("Total", t)])
        if self.first:
            lines += ["", "## First differences", "", "| Change | Inputs |", "| --- | ---: |"]
            lines.extend(f"| {change} | {count:,} |" for change, count in self.first.most_common())
        if self.failures:
            lines += ["", "## Findings", "", "| Input | Finding |", "| --- | --- |"]
            lines.extend(f"| `{ident}` | {escape(problem)} |" for ident, problem in self.failures)
        if self.changes:
            lines += ["", "## Changed cases", "",
                      "Ticks start at zero. Fields are relative to the tested fighter. A dash means no recorded mismatch.",
                      "", "| Input | Change | Before | After | First fields before | First fields after |",
                      "| --- | --- | ---: | ---: | --- | --- |"]
            for ident, change, a, b, x, y in self.changes:
                lines.append(f"| `{ident}` | {change} | {a if a is not None else '—'} | "
                             f"{b if b is not None else '—'} | {x or '—'} | {y or '—'} |")
        return "\n".join(lines) + "\n"


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    runner.save(path, content)


def run(args):
    pattern = re.compile(args.filter)
    audit = Audit(args) if args.after else None
    if audit:
        check_rules()
    rows = []
    requested = 0
    for slug in CHARACTERS:
        if args.character and slug not in args.character:
            continue
        frozen, prior = baseline(args.before, slug)
        primary, selected = targets(prior, args.scope, pattern, args.category)
        if not selected:
            continue
        requested += len(primary)
        rows.extend(case for case, _ in selected.values())
        if audit:
            audit.add(slug, frozen, prior, primary, selected)
    if not rows:
        raise ValueError("No inputs matched")
    runner.validate(rows)
    if args.export:
        write(args.export, b"".join(runner.encode(row) + b"\n" for row in rows))
        print(f"Exported {requested:,} requested inputs plus {len(rows)-requested:,} controls")
    if audit:
        t = audit.totals
        if len(rows) == TOTAL:
            if audit.prior != COUNTS or t["old_checked"] != TICKS:
                raise ValueError("W31 totals changed")
            if args.allow_point_release and (t["revised"], t["controls"]) != (72, 232):
                raise ValueError("Incorrect number of release probes or controls")
        if audit.host != runner.filia.digest(args.build / ("filia-trace" + runner.EXT)) or audit.checker != comparator():
            raise ValueError("Host or comparison code changed during audit")
        write(args.out, audit.render().encode())
        if args.details:
            write(args.details, b"".join(row + b"\n" for row in audit.details))
        print(dict(t), len(audit.failures), "audit findings")
        if audit.failures:
            return 1
        if args.require_clean and t["matched"] != t["cases"]:
            return 2
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, default=ROOT / "build/roster-full31")
    parser.add_argument("--after", type=Path)
    parser.add_argument("--build", type=Path, default=ROOT / "build/roster-w31")
    parser.add_argument("--cache", type=Path, default=ROOT / "build/.roster-reference")
    parser.add_argument("--after-cache", type=Path)
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--scope", default="full", choices=("full", "open", "targets", "differences", *GRADES))
    parser.add_argument("--character", choices=CHARACTERS, action="append")
    parser.add_argument("--category", action="append")
    parser.add_argument("--filter", default=".", help="Case ID regular expression applied before adding controls")
    parser.add_argument("--export", type=Path, help="Write the exact selection for compare-roster.py --cases")
    parser.add_argument("--out", type=Path, help="Write the Markdown audit")
    parser.add_argument("--details", type=Path, help="Optional JSONL with both first differences and every selected ID")
    parser.add_argument("--allow-point-release", action="store_true",
                        help="Require the independent point-release traces and unchanged throw controls")
    parser.add_argument("--require-clean", action="store_true",
                        help="Return 2 for any remaining non-passing input after the audit checks succeed")
    args = parser.parse_args()
    args.fast = True
    if not (args.export or args.after):
        parser.error("Provide --export or --after")
    if bool(args.out) != bool(args.after) or (args.details or args.require_clean) and not args.after:
        parser.error("An audit requires both --after and --out")
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
