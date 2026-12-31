"""Shared verification guards, strict parsers, PNG checks, and atomic I/O."""
import sys

sys.dont_write_bytecode = True

import csv
import hashlib
import io
import json
import math
import os
import re
import secrets
import stat
import struct
import unicodedata
import zlib
from pathlib import Path

MAX_FILE_BYTES = 64 * 1024 * 1024
MAX_PNG_DIMENSION = 65535
MAX_PNG_PIXELS = 100_000_000

CANONICAL_FIGURE_REL = "figures/diagnostic.png"
CANONICAL_FIGURE_NAME = "diagnostic.png"
CANONICAL_FIGURE_SHA256 = "5f3fb48c1a3befdb8a180fa06d702bb432f8c7cc09279918a3ab5bad08a49cbb"
MANIFEST_NAME = "SHA256SUMS.txt"

EXPECTED_PYTHON_SCRIPTS = frozenset(
    {
        "figures/figure.py",
        "verifier/audit.py",
        "verifier/extended.py",
        "verifier/extra.py",
        "verifier/lift.py",
        "verifier/lower_audit.py",
        "verifier/mutations.py",
        "verifier/petersen_sat.py",
        "verifier/release_guard.py",
        "verifier/run.py",
        "verifier/verify.py",
    }
)

EXPECTED_REPO_DIRS = frozenset(
    {
        "certificates",
        "data",
        "figures",
        "paper",
        "verifier",
        "witnesses",
        "witnesses/lifts",
    }
)

# Pinned SHA-256 digests for all immutable release files.
IMMUTABLE_RELEASE_SHA256: dict[str, str] = {
    '.zenodo.json': '5a49dcc80200c292662908fcdf804702fb0dd1909139b672bec21a0eed14fe3d',
    'LICENSE': '87139eeaa93ec7b45b301588027b7eac36bbdf2a43389ce15e93724649624c5b',
    'README.md': '0264fa42e55e72535222d0ae3d67445588ca47d2325eb12789253deafc75351c',
    'certificates/drat-trim.c': 'd834b649f437e091597f5347f259b9f681087f89ca0844d0cee250a1a1a0c2ee',
    'certificates/petersen.cnf': '62d5dd109a80346e0b86fd3a9c9a870e1335846f8e1a521e827b20fade5ae282',
    'certificates/petersen.drat': 'a198f728dc07176ccb5e3152476482dfd5858fbca07562925d54cf02cd671637',
    'data/dead_end_ledger.csv': '66be132f7fcc0968b483d40c381108dac5e037c2095adb86c42963b3efec8522',
    'data/extended.csv': '020bf10b4aa9680228a1b955c3d300a23dfb57bf7fb112af3e53de062986cec0',
    'data/extra.csv': '41d01b97aa5d97194d4a3bedae6872415f348a620aee5f4304baba6679f92ecf',
    'data/index.csv': '923619ea3666e3b389f7ef22675d15af0eb7b207e8749556d466195406d46365',
    'data/lifts.csv': '9589cda52b40c360f5ecfa0b3dac0a1da40f3e1364c1a4960f49c91fd213b581',
    'data/runs.csv': 'cd26327b3ae7e72d17bcd33524a019078f9afa729a6d6c0137607222fdcff9c6',
    'figures/diagnostic.png': '5f3fb48c1a3befdb8a180fa06d702bb432f8c7cc09279918a3ab5bad08a49cbb',
    'paper/prior_art.md': '3a7bebb595f6af13980f32ac041051e8bf03bafdc8ad5cf5099d192a5921fd97',
    'paper/proofs.md': '0a4e2521269d0cb60b8cdacf3c8d08a1aca9820e831e68a0b6b26de530f7fe31',
    'paper/summary.md': 'cd36f1966e3c4e24a9299c23d2b445d3944576b02f3d018011f682da1fb42c49',
    'verifier/control.csv': '5321da560ab6d2e5f9982563ff4479d58a7f4f72d44f52371ece04dff4ef661e',
    'verifier/corrupt.csv': '4c739c3e2ba4dfa88b99cb647ad8d262b4700c1c1b4eccbb9557d5b12e68da62',
    'verifier/reproduce.sh': '724cd9060bc37b20efb2f01421622701a24a9cab7d832d1214c4090adf484c4e',
    'verifier/search.cpp': '6f704babe8559f4466e29c53c640d3672acead9347a48fddd0f599b3396536b4',
    'verifier/small.cpp': 'b1c8a3aa6c30fb0f2f93934ba62fd79d0a3e7e2024fb1451bef229e35b390930',
    'witnesses/M10_0.csv': '98b153d381bd870a1e01ea33b192cc0b198e68b6e4ced54d60cb6047be3f023f',
    'witnesses/M14_0.csv': '6d60689bafd97d6c731516d5f145015742124d497ec45a045cc862664b0d7903',
    'witnesses/M16_0.csv': '15dd312113a1846cc7b6b7547b70c2b6fe3a77180134e016ada59760f0edc182',
    'witnesses/M4_0.csv': '1a5017ceeac545af1f20e6e07fc37d5c9114010bcda9a2f5922836405867d4be',
    'witnesses/M6_0.csv': 'edfda1d6d32a327d84989ff57739234d90614eca65ebfed7bd7ec8da573f6988',
    'witnesses/M8_0.csv': '00e47e8fbf2b2efcf29f955520186715e6c4b83aa950538acda8e1ab1eb7f492',
    'witnesses/P10_1.csv': 'f751aa9c1896c2d030a9bf9a3f5e6f7affe37b2235e900fe97ff8697e08a66e7',
    'witnesses/P10_2.csv': 'e1c3cf4e277cc4890005056cc661bb4a392a3c766dfc04396c10eb0d45e93e83',
    'witnesses/P10_3.csv': 'e129e430ddbde0b2a71d758b99e2fab47b5766f478383ed06b9f214de0d4d557',
    'witnesses/P10_4.csv': '9e2a9c8d64da5413d71dd01453f5810aaf9ee26fb04ae3ff207e1c983696bf26',
    'witnesses/P11_1.csv': 'f8283696cd2ed93a972dec37899cca8ef0a5c46139af4e3e27acc49fbde82a19',
    'witnesses/P11_2.csv': 'd06c4a369f40025bb58e8e701fe9266b4211ed48a6f225c95c0908679a9e72aa',
    'witnesses/P11_3.csv': '5cf84b6165e73e8bc956b5d654eddb5da92407361342685d01b79764b73ccf56',
    'witnesses/P11_4.csv': '4f08575cff3c62526f62873aec4865443f86b7637fe5343039614d72f03b66d1',
    'witnesses/P11_5.csv': '2fce7274faa44ebf6019ca30f21c97e5e44e112a96904c2b8f235ce1170613f2',
    'witnesses/P12_1.csv': '289b00bceca02e63022688460a52f2488ade624eb2f9be07a5008e3e34617726',
    'witnesses/P12_2.csv': '2a41884d700f29df05568cbad4bc3cc1d98849392cf8dbd3da309ed8de0e7319',
    'witnesses/P12_3.csv': '396016d9b2ce7bec87201724834d01121b12ab7d7d6d9558491f5b808cad377b',
    'witnesses/P12_4.csv': '7d1cb9c54018ab9226d356afb4da7addd6736407656f63462a40768804b83685',
    'witnesses/P12_5.csv': 'f1afc8cd08a948f57d33e5a822110eb33a67269c082e699f4bc89eef66b2cb19',
    'witnesses/P14_1.csv': 'b32001379e890497352ed2b23e64eca7e06de97d769c60e2880f0e1def24a2ac',
    'witnesses/P3_1.csv': 'e114e7dce78580ddfcb80def2679b0bca776d068692524032e1fa56c101cb61f',
    'witnesses/P5_1.csv': 'eb8a34a3f7fb3fa8a0ff2869ff3a0a0588a8436c58409f0a44f1f4d7f4c8048a',
    'witnesses/P6_1.csv': 'f758eb2b8adb2931f14a2d72665b2fbb040449f84e0c84115b2f3bd1405140f5',
    'witnesses/P7_1.csv': '09b7d9a34543127d7fb33316993f46c57e95d34ba133f51ef8c5a14ccd170171',
    'witnesses/P7_2.csv': 'eed4da6b740ccd0eeb24699d405e86563ef7f422212ce5cc6b017a2dde8cceb7',
    'witnesses/P7_3.csv': '8a0c4e67dac494634e663f40e61f74ead9d49d3ff40ad586916846d2713490dd',
    'witnesses/P8_1.csv': '15fc8d9c37e2c15ad02a4fc10df6490293505ddd19028f4fbfa6b6e50aab22e3',
    'witnesses/P8_2.csv': '96b624ee38f41b560fbe4b86be974278c58b379683408c2f3331d8aeda4a8741',
    'witnesses/P8_3.csv': '981073b2bbb6e9cf10707509f87b9a9d59009a397f48c1bd04fc43a9c80c035c',
    'witnesses/P9_2.csv': 'f286b9de274b448d992c89d3940a54d8a342a6dae278a810b334b56640ff08c9',
    'witnesses/P9_3.csv': 'c30bb40704083176078892f206af5e82e3aa54247ca9f4ecac99a6f785a2bdee',
    'witnesses/P9_4.csv': '462e4ed99ae57ca4e35e017af084eaba27972c0b28d895ba952babef102a19e6',
    'witnesses/lifts/lift_M120_0_from_8_0.csv': '37881784efd8743553cbd616c8f98444da6254438e2e801b06c62e4ddb394dc3',
    'witnesses/lifts/lift_M126_0_from_14_0.csv': 'fefe6600b2de78aaf46f9d07802ab4bc34085d261116f9fdeff69b1c437a53d4',
    'witnesses/lifts/lift_M12_0_from_4_0.csv': 'b1694e5e58ecb977ccbe97f9ec1ec58eb22e40d7ad00dae8d17bbf44ad7324f7',
    'witnesses/lifts/lift_M144_0_from_16_0.csv': '1063c4433b5d9628ec52f376aee16655f2da2b4677c52a5e4e46449b36724384',
    'witnesses/lifts/lift_M150_0_from_10_0.csv': '19cbfb5c15fec715a77a0b8b77a132d23f9949c766b6be20e4efe826fbd75ce6',
    'witnesses/lifts/lift_M18_0_from_6_0.csv': '6bb52ff2b7823f7761eb0a62145b8712d4f5fe897c724fe390045d97eb0fe9a0',
    'witnesses/lifts/lift_M20_0_from_4_0.csv': '181ff293a043e03c67b8b071c5f4d7bd33a141d52b30099b0778d207b79ff8d7',
    'witnesses/lifts/lift_M210_0_from_14_0.csv': '1056a1ab3370e4b24864d21549dcff8832fbb9f9f900a9b3af582d7ef489c8e8',
    'witnesses/lifts/lift_M240_0_from_16_0.csv': 'd403aa088e82c402a178b930398696082338a2429de8c5341ff5f156ce7869da',
    'witnesses/lifts/lift_M24_0_from_8_0.csv': 'd2d1ef54dced7a9a9357ba32d355e6899e24c8bfcb6cd49b74e344d292ef6545',
    'witnesses/lifts/lift_M30_0_from_10_0.csv': 'bce1a93dca971dfbb7ace483d1ac4cba10809f6fa49287a09675b85a444d66dd',
    'witnesses/lifts/lift_M30_0_from_6_0.csv': '4c52451f753cdfca43dce04ec43f5bdb8f93a6531534aa07e90994f90345f717',
    'witnesses/lifts/lift_M36_0_from_4_0.csv': '2caf0ff5b26db52a41e9957f655a59d89f5b6d30213ddd5a6fdb9bb67d6aa163',
    'witnesses/lifts/lift_M40_0_from_8_0.csv': 'cf77d30a20bb47e63c4210c105b66f6e7315efc0ac04058a95e844be579a8400',
    'witnesses/lifts/lift_M42_0_from_14_0.csv': '492e1ed9db3bb09288830f6c6a06efa0a395ba49a80a7132a9cbf5e9c21b8ae6',
    'witnesses/lifts/lift_M48_0_from_16_0.csv': '251f227006a461b32b7fd522d5b8fd0780710bdb6c3dc1c16ee2b53f0552c95b',
    'witnesses/lifts/lift_M50_0_from_10_0.csv': '91b2182a5470faba1db4691fb1e73714197d8d178dde2d44e176454285720f9b',
    'witnesses/lifts/lift_M54_0_from_6_0.csv': '0efbd3c69839edc6981a135f6b1a6635b8fdc3a6bc7eedf5151a85f20a7ce306',
    'witnesses/lifts/lift_M60_0_from_4_0.csv': 'd3313153e4834477413f4ec0bdeb2d46f05f8f66a9e0de04daf8bf0e762b30c1',
    'witnesses/lifts/lift_M70_0_from_14_0.csv': 'bd84d1db9cab91d24e124b4f72515f82681a4067def90f5a51d52c69d3ec557f',
    'witnesses/lifts/lift_M72_0_from_8_0.csv': '8cf5f8d4764c5d3abdaf1ae145cee1cf38adce5be608ab924841845e54f873df',
    'witnesses/lifts/lift_M80_0_from_16_0.csv': '62f8fd8663a906ffbdab7298f351113f9e377e3fafaf162f4381654a3c6ef690',
    'witnesses/lifts/lift_M90_0_from_10_0.csv': '84fee18228d1a7437288dab076352b413deba6e0478059fb7160bf9b6c872d02',
    'witnesses/lifts/lift_M90_0_from_6_0.csv': '0ee3112e6d73ed21ecea4648af42c346bf7cad9a864b0fa3cbb5992c817f80dc',
    'witnesses/lifts/lift_P105_16_from_7_2.csv': '6457669ea32330cee323d1288ea452759e9c696d808091a4ab719eae6b75c8ef',
    'witnesses/lifts/lift_P105_1_from_7_1.csv': 'a49bdb6fdddef6a900eea2899d6c9621151c181e12cd03a661a674a528e4d68b',
    'witnesses/lifts/lift_P105_29_from_7_1.csv': '8516cab5c6c714c6c185fc3ab04aa7e3c3fbae8e499c664307114ad66012aafe',
    'witnesses/lifts/lift_P105_31_from_7_3.csv': '3ad5ea291b6f85286eef0f07f2c6bae99cba8a26724ffc3ab99e8a65059b75b2',
    'witnesses/lifts/lift_P105_44_from_7_2.csv': '960fe07abd4aabd8d4f13a40810482946656733873a5513b8315f00b757e5401',
    'witnesses/lifts/lift_P105_46_from_7_3.csv': '0be96bddaf23e4555e072e4bb3fdd1835420625203520258f419898e31e6b65d',
    'witnesses/lifts/lift_P108_1_from_12_1.csv': '8076853833f6a2fe751853c46c25d7afcca24c783505375dbfb392047e4d215b',
    'witnesses/lifts/lift_P120_14_from_8_2.csv': '93130e3e65b62eca6735b27c696881d6daba7b3544e9d81e4ee2df99c4ea03ac',
    'witnesses/lifts/lift_P120_1_from_8_1.csv': '138aed25b5e8ddc3aaca9610b8d78d2d9649fc195e5bdc7921d0bb80c3d0c86b',
    'witnesses/lifts/lift_P120_29_from_8_3.csv': '708d802d4c404337e885f6cbf71276bf1cd99f7b55cc3a17b295384291cc4796',
    'witnesses/lifts/lift_P120_31_from_8_1.csv': 'c0507cb9007f4c1234f63f8156a734e5c251787fb046d3218e7c272d196c676f',
    'witnesses/lifts/lift_P120_46_from_8_2.csv': '68906b5e31cf18a7f6c9eddc8c772965786112d8fd1170869eafbd4827f2709f',
    'witnesses/lifts/lift_P120_59_from_8_3.csv': '7b01ddb7634d666a93557f38136cb988951663b0a61079aecb231d0d2449a07e',
    'witnesses/lifts/lift_P126_1_from_14_1.csv': '5676d7099c4c388948fe1c674419db52f07d8283fc0caef05145dceab8a08e0f',
    'witnesses/lifts/lift_P126_55_from_14_1.csv': '8fbcf10b08403657eed714476093b794dbb173185ac2dab54fe4c41c729f09cf',
    'witnesses/lifts/lift_P150_1_from_10_1.csv': 'f284ccbb75dd200caf8a25187f53c63519d3b32b5932c670489fcdd49b9daefb',
    'witnesses/lifts/lift_P15_1_from_3_1.csv': '2a01d406a7534f7978d55931f0c7036bd5e0d7838064e140646115dd7f2d863e',
    'witnesses/lifts/lift_P15_1_from_5_1.csv': '0a660bb6d9a6132dcf6393c98f8f623e7798f62d178fa20d91fb62889f7762e2',
    'witnesses/lifts/lift_P15_4_from_3_1.csv': '46d70e63712d93a8611b30df731508c0db84d50216342f5153219a1d666351ee',
    'witnesses/lifts/lift_P15_4_from_5_1.csv': '9a45bd1ea39f409f07ae07a29bfeeea192daa0ebe96790276e458d7ad16d63c0',
    'witnesses/lifts/lift_P165_14_from_11_3.csv': '169debc95be4d21a19b1c76a4419d6ab564417e0935d3b7c29f6e07b05d1d8db',
    'witnesses/lifts/lift_P165_16_from_11_5.csv': '71baa8c7710818c7a1dab9cfc3873757f3b4d541aaea51be08ab510117c734a1',
    'witnesses/lifts/lift_P165_1_from_11_1.csv': '1a9b968e49497c2091fcaa60c85c14d78c665d6632b9c7f1f0a8bd7a324a8a1c',
    'witnesses/lifts/lift_P165_29_from_11_4.csv': '1b31054fbd863d1a8df6af6de5bf950c7a1832436c52cd8c6d7f81497221a90d',
    'witnesses/lifts/lift_P165_31_from_11_2.csv': '30f3c8f3a429a44fb9ef0f293125aa05f2017acdbb53de8229700920bdc054f5',
    'witnesses/lifts/lift_P165_46_from_11_2.csv': '9cbd6c02de48682e9b1d24d552582ad799911dae0b024dfd01db8700f9521db8',
    'witnesses/lifts/lift_P165_59_from_11_4.csv': '6e2360d1893c0f1fdc9c37371eb192e86eb7f730a86873b60d296155c3923c52',
    'witnesses/lifts/lift_P165_61_from_11_5.csv': '1d8f489a4751050d4c41eb39ff649a8ec0247a62bbb86fdc00ea2ca067aa3494',
    'witnesses/lifts/lift_P165_74_from_11_3.csv': '0231325dd5ae0c6b287554168d7318bdbe6a37d61f409f3859744f7bf2f374ba',
    'witnesses/lifts/lift_P165_76_from_11_1.csv': '5bbc11bb3d2511c28f1d489195521710b8681b99902d621258c9bc48a2d2c3da',
    'witnesses/lifts/lift_P180_1_from_12_1.csv': '865de341daa229d68a35fb8d687fad484a5b645e07b137cba87bc7d7ad54f9fc',
    'witnesses/lifts/lift_P18_1_from_6_1.csv': 'd6bf8d022542a40e0fd05c040db74e31025ff1480be2d4511b4b90ee99196c76',
    'witnesses/lifts/lift_P210_1_from_14_1.csv': 'bdc4b3c9843ac2e4408a0df1284c552b348a24f9481f81f907ff5157ff57f47c',
    'witnesses/lifts/lift_P210_29_from_14_1.csv': 'b550d1f19c4eaa2c428a8f4e66a814d8f5b16c14bc1c341f2f5bccd787c6e1e1',
    'witnesses/lifts/lift_P21_10_from_7_3.csv': '551fda3daf86cd3274b6af9eb16ea40413798d848e27c206eef6a37d21d0c7c8',
    'witnesses/lifts/lift_P21_1_from_3_1.csv': 'c8e3aa92b001796ab6450ab5c13c54ecbf6c3ebb72eeee113b002abbb1bb6ed5',
    'witnesses/lifts/lift_P21_1_from_7_1.csv': '0d05881d8d075a75445a8fdf8df91cb2223167363fec72f273d05a48c1387b9c',
    'witnesses/lifts/lift_P21_2_from_7_2.csv': 'c5c33da87de2086929b886a6eb1b628ba0536cf316882695ded08f38cab13704',
    'witnesses/lifts/lift_P21_4_from_7_3.csv': 'ded52341013d984b811ef0136d0dec1ec822dcac5ad9947779961174a09e5676',
    'witnesses/lifts/lift_P21_5_from_7_2.csv': 'e7e3506fd238bc924ac2f8a1af0ebe8f7876306060b24c1fddaba743af3e47e3',
    'witnesses/lifts/lift_P21_8_from_3_1.csv': 'db4152d00c89e88e9f883816e4b615e9ae17986d83eefffb2c3c69d3cf8ecab1',
    'witnesses/lifts/lift_P21_8_from_7_1.csv': '3f442ea6a6ca79dd1d3c442bad0e7e900ff5fed9d85bd999032304655ceef0f5',
    'witnesses/lifts/lift_P24_10_from_8_2.csv': 'dccaabc5664079b8ac3826387c89904f483d42e2477d5473936c2fa452f1b099',
    'witnesses/lifts/lift_P24_11_from_8_3.csv': '14105dbc23000a5c38c422545b9e96927f6a88f32f0bc11b12ca0a2cf028c78b',
    'witnesses/lifts/lift_P24_1_from_8_1.csv': 'b5cfffaa7bcd1c84706d82062ea5ea715fc950a34746cce10bb2b36571c538d9',
    'witnesses/lifts/lift_P24_2_from_8_2.csv': '9dd94ba1491d50a2ee56657732f1d81dd0005d379c363f8f507e2dbc4a62b014',
    'witnesses/lifts/lift_P24_5_from_8_3.csv': 'd9854e5fb3b54d2c14b12b102f58e475dddbba043371666facfc796e1ef4e07d',
    'witnesses/lifts/lift_P24_7_from_8_1.csv': 'b4b701c12f8aac20a4239f21449ae4dd42d3d75ba36c1c05077a9a24782d6583',
    'witnesses/lifts/lift_P25_1_from_5_1.csv': '595a2d3f107e36d6727737ddd31a6be3fbd66ad06bf34a140beb91650fcfab58',
    'witnesses/lifts/lift_P27_1_from_3_1.csv': 'e048f9090ed822e782c1e8839e67f4cf870941f0d317031f6c248645f10ba83e',
    'witnesses/lifts/lift_P30_11_from_10_1.csv': '3883a761acfa699ae347a3b32b36475f35942b4bf3f7944523ece37909699ae5',
    'witnesses/lifts/lift_P30_11_from_6_1.csv': '67b7656054d85659c395d57f8d3df7814f41919a4349faac8a3d6d2a8ecb856c',
    'witnesses/lifts/lift_P30_13_from_10_3.csv': 'f83de796633b09bc21e267c5b84895cfe31598891e4e5a2a16ae9f7c6c2f1e30',
    'witnesses/lifts/lift_P30_14_from_10_4.csv': 'f842a7155ef78f77ad4120b123f685bd3098ee32429b8c483e52dfa89f7a1f67',
    'witnesses/lifts/lift_P30_1_from_10_1.csv': '07f705ca3cd7896d170bbe9e8a99b83b1e96c35fb3be571a68d575e1b1331a98',
    'witnesses/lifts/lift_P30_1_from_6_1.csv': 'a7058c2b42651dcdd26f1a5a9cea6ca9316dc070321d3044a549990fa6161869',
    'witnesses/lifts/lift_P30_2_from_10_2.csv': '3d9c7105694b73729ae1f482ce7ee72c673a96cadc62d87a87bd42f6bcfc2971',
    'witnesses/lifts/lift_P30_4_from_10_4.csv': 'd8e11fe065ccdf6c531a89f1c9b5ff8e4d43ec794f6d7400fca1856b0bc325a7',
    'witnesses/lifts/lift_P30_7_from_10_3.csv': 'c56ae982b7c08e3937b6da658bd8c363f0940dbe76f9e29fc98590573d79065d',
    'witnesses/lifts/lift_P30_8_from_10_2.csv': '2745a22d25e459e9bf91f56cdc34fb2f9c35cb903f0f5642973db0c2e1ecd327',
    'witnesses/lifts/lift_P33_10_from_11_1.csv': 'ae6117e888d771e8129f3738f63a2e83ddda3649038d2547c7ca050ba77271cb',
    'witnesses/lifts/lift_P33_13_from_11_2.csv': '9e3d70fd820e06e4ee008a72cd40668792fdd99e8dc34c140e6196eaf5c1c13d',
    'witnesses/lifts/lift_P33_14_from_11_3.csv': '44e4ccc34beca11fad33ee0b3cfe1a99a1c699cd66d53330797041e09ef38b36',
    'witnesses/lifts/lift_P33_16_from_11_5.csv': '58e98f11de1c3758a7c8237a02b0912dc096314d61c6ad7dd7fc5ebda5f30cd7',
    'witnesses/lifts/lift_P33_1_from_11_1.csv': '91241a596a65e4e0ed870a0044da1950e6e2ff459f454662610e6c9f04d0ebfd',
    'witnesses/lifts/lift_P33_2_from_11_2.csv': '274f7075ced41b7b416c0440178b7c4bee415fb08e418b555bed9b6e777b0601',
    'witnesses/lifts/lift_P33_4_from_11_4.csv': 'f46cc3ecb6aca5b64a4ad8ffa27befd1a149d3ef20371352b5a91b9ac53e3180',
    'witnesses/lifts/lift_P33_5_from_11_5.csv': '4e709dd5fea9a1a4d7a3185f1e2d573b864bd1168fb52887186f27c35e6a8618',
    'witnesses/lifts/lift_P33_7_from_11_4.csv': 'cdd6e2868276316a52f134c668302bf4f10952cf272d2c308f1556d05efa4474',
    'witnesses/lifts/lift_P33_8_from_11_3.csv': '19352349fd720925a314a342f65f2ca6fe2ac90b9d8e300aa563dd0a6d979f3b',
    'witnesses/lifts/lift_P35_11_from_7_3.csv': 'd7464e48848bf120bd5dbe7cef824a82853e5fce38a749b9379fb0355cf3663a',
    'witnesses/lifts/lift_P35_16_from_7_2.csv': '4da3c8c1412e65690889148459fa90a6bfb43a34684f88c0aa11469726e99e12',
    'witnesses/lifts/lift_P35_1_from_5_1.csv': 'fe7a223002ebdd5823c4933afa8c94e6f4eed573f7045479e77d8d4fe5f6e61e',
    'witnesses/lifts/lift_P35_1_from_7_1.csv': 'dbf623db056242962b496e34c1e04bbe729e1de62e503f48d395f6582561eb03',
    'witnesses/lifts/lift_P35_4_from_7_3.csv': '2610b1c1e2d8e80ba0de563178e83f39abe6036868bee4e2daf07714d7e80866',
    'witnesses/lifts/lift_P35_6_from_5_1.csv': '4ae0e0b4cb97f43daa0f58d51efb058d86b3a263232d9dfe2f2f7d9a2fae5819',
    'witnesses/lifts/lift_P35_6_from_7_1.csv': '28784a69fbc2489e4957dc6ac11a10962f7e1e50315ada7a83f39213ce381c8a',
    'witnesses/lifts/lift_P35_9_from_7_2.csv': '30ab95948d9fe56d3e8f3bdb6ddefd8f9046f1ebd3199267b82b0b77502512c0',
    'witnesses/lifts/lift_P36_1_from_12_1.csv': '8091c3b07ed405ca7c285ed4d72148e231eceb9b2e991a3702298ff20646ec67',
    'witnesses/lifts/lift_P40_11_from_8_3.csv': 'e70abf70b6e9c483baca49b4ee4f9574cd14582eec4ef2ea4d03bdad1132cbac',
    'witnesses/lifts/lift_P40_14_from_8_2.csv': 'c077550e1883ec7b8b04e5defcbda17246e602d2d49a93d66962d6b5014e19fe',
    'witnesses/lifts/lift_P40_19_from_8_3.csv': 'b71bbdef9aeee4e175aa427bebd167d8844de2a3c38fad7a0ea52fa9ca5508c8',
    'witnesses/lifts/lift_P40_1_from_8_1.csv': '9c1725f9be9bf53f6f0578e0dfb9dc914bdb8277fbb3c5639e5bd1939680a098',
    'witnesses/lifts/lift_P40_6_from_8_2.csv': '2cd9ae79bca4dc544ed4adc2657347781c871c9a058b3a883432bcc1df6620ac',
    'witnesses/lifts/lift_P40_9_from_8_1.csv': '4250bea17b9759c9643c96d89da0dcc7c799c48426a13d019b2a95c6435409e5',
    'witnesses/lifts/lift_P42_13_from_14_1.csv': '28605f6f31f894b0b150063244d8bc09ede482d3885832fdca5acb365d1efc8b',
    'witnesses/lifts/lift_P42_13_from_6_1.csv': 'f239f8d3ae98704fbf7d2b41aa2294b2562498701d404ef42b8aeb122b3fd6d5',
    'witnesses/lifts/lift_P42_1_from_14_1.csv': 'cd1f40823bd96e42c5fea9fce654a68935dadc7b3c744c56629df8d125424977',
    'witnesses/lifts/lift_P42_1_from_6_1.csv': '53439a8d7f54b04c4a7a8aef3667146ffb9cc5efc4ec40edfde459b634fea40b',
    'witnesses/lifts/lift_P45_11_from_9_2.csv': '0467a18a3d467307fd6ebe543bb26173ab3a03f48d40e05bfa99a0792af1aebb',
    'witnesses/lifts/lift_P45_14_from_9_4.csv': '44646f3be3dc78e1f652ae1cf543abfc73ca43a25c1c7d5fadc050e5f86e6a2e',
    'witnesses/lifts/lift_P45_16_from_9_2.csv': 'a5b6ec1730adb0b78c7ce8a0c4b9022ac74d22ed18645df9da58c8bb92df193a',
    'witnesses/lifts/lift_P45_19_from_5_1.csv': 'd55e7a4811eb4bf2aea78c1f55cc9f38ad4fa221b89bf23c0acca9423c69cfc0',
    'witnesses/lifts/lift_P45_1_from_3_1.csv': 'cf648a0514eaabbe66ad86146464b97890b4aae96262d9b17438a88bf95b3127',
    'witnesses/lifts/lift_P45_1_from_5_1.csv': '0865d3c1bda7e7ea1497dd8c7b3dd1db0f49e1fc41f42938c4f7efa4357658dd',
    'witnesses/lifts/lift_P45_21_from_9_3.csv': 'a54e366b3ed8fb9eebf750bd04101486cc36123ff3f1c50a4c13c07691e94749',
    'witnesses/lifts/lift_P45_4_from_9_4.csv': '1ba8347af00db2bd70ef977d4f1b022a47aad6aad05e4345d58709d73ffd9e80',
    'witnesses/lifts/lift_P45_6_from_9_3.csv': '65f5d0c79732cbe9046c894b41c88eed4e3191029ed8c69359551186c21cca95',
    'witnesses/lifts/lift_P49_1_from_7_1.csv': 'df809f7b64d1cc9d8b96bdd284ff9a83c3c95c5637d3eb89e873aa74e6c364a9',
    'witnesses/lifts/lift_P50_1_from_10_1.csv': 'ab53d855b1dd03a3fc6101f5863cbc2e69609e884c93bff3eac0374a13df2f8a',
    'witnesses/lifts/lift_P54_1_from_6_1.csv': '0aac65a88766e2d3a5643d0f34db89f752e1da1295bea21abc8427a53f53dd96',
    'witnesses/lifts/lift_P55_14_from_11_3.csv': '35b496f250c6314b2765b310d73702f82f9276aae42d19e04e8fd396df6dab82',
    'witnesses/lifts/lift_P55_16_from_11_5.csv': 'dace61ffcbc8002b92f554c930628f8a9d95409c89f81a3082c82e7a1aa8f5c2',
    'witnesses/lifts/lift_P55_19_from_11_3.csv': 'c5976d186f78416a1506a726887ebe976234adcdf930d7e8c9908c0a0c52d719',
    'witnesses/lifts/lift_P55_1_from_11_1.csv': 'c7270aabab86127a6f171fbbf57d574094e022d90b9da45555e3e17b4b4d3f24',
    'witnesses/lifts/lift_P55_21_from_11_1.csv': 'ac4800ebe4775a4e020a2a748faeeb26f06d9b6135561bfe47858ac002575fd0',
    'witnesses/lifts/lift_P55_24_from_11_2.csv': 'be983676600f4b4f185f38390589b143de072cef7d988d7df515192fd0004a30',
    'witnesses/lifts/lift_P55_26_from_11_4.csv': '1eb15c49e7cb739860bbc9b1cbbdaa709d1e54e4ae4afa11c363402cece93cc1',
    'witnesses/lifts/lift_P55_4_from_11_4.csv': '39638ceb6f8a1a896ade5cfbf3484cc26b8f5308e6f76c431a48b35f087c3e4e',
    'witnesses/lifts/lift_P55_6_from_11_5.csv': 'eae7c9dbf1b61c6b041b6a62b62424904991c4f7476ed54637b7c0340ccbdae6',
    'witnesses/lifts/lift_P55_9_from_11_2.csv': '0c1d845df581858eeea44e10e8da8b1f6eb52ac7a36fcc32b3dfa851e9800f16',
    'witnesses/lifts/lift_P56_13_from_8_3.csv': '79b151cf9ea1d2884b1101fa1c7432a67da774209e67fb5256031855b4578071',
    'witnesses/lifts/lift_P56_15_from_8_1.csv': '28146da7809f439c66912395d1f52ae6db49678d20a6b7098c4d4734708e19e7',
    'witnesses/lifts/lift_P56_1_from_8_1.csv': '337af45096b436ee66c7a5ea694aa08943dd66958e243e49d490afcd582190f8',
    'witnesses/lifts/lift_P56_22_from_8_2.csv': 'befa79880a66c6b5ef8fb868a4f4895ae92af456da5fd3719f3cea3dd3847a43',
    'witnesses/lifts/lift_P56_27_from_8_3.csv': '825785551dec41f6913249c70ae75d988d0b64939b156ee34820627234146124',
    'witnesses/lifts/lift_P56_6_from_8_2.csv': '457059104fe92cda428f2d371fc013a0a900d691697d1f1434f8d9c758517173',
    'witnesses/lifts/lift_P60_11_from_12_1.csv': 'a87463f92019a0e9628ce80f137df47c01e91a73171f612e3dbdc1bf3900b5a1',
    'witnesses/lifts/lift_P60_14_from_12_2.csv': '4381c2d616da4ea8a8c94d2f0ae27ec9cc278700719aec4bfbba1c68530a9874',
    'witnesses/lifts/lift_P60_16_from_12_4.csv': 'dc45e0d2f4cf75fda7d31301630350f9ed9f4a82b0b21d8f64d3be8bf0bace87',
    'witnesses/lifts/lift_P60_19_from_12_5.csv': '76e1cfb63f506103516bb51f35424f20cd1691a378d66634d7cf04834aa9bea2',
    'witnesses/lifts/lift_P60_1_from_12_1.csv': '86b4dc0a151d8de1697922dbe4ad4a838e20c7e16b2763d23d09f146e39ada60',
    'witnesses/lifts/lift_P60_21_from_12_3.csv': 'cd54f1e63f0df715c499568f66ff61900d37ba07a91f9a3af5a5faa2b75cffd5',
    'witnesses/lifts/lift_P60_26_from_12_2.csv': 'ad80feec97cf63af77e3a8e737fbeb0f004dd287cc7595cb4cc6566ad93a61eb',
    'witnesses/lifts/lift_P60_29_from_12_5.csv': 'f7060ea4f063014dab80c5061835b0e65014e01bbf33cad104ed21dcb758f058',
    'witnesses/lifts/lift_P60_4_from_12_4.csv': 'e7e1a26d032212644ca71f135bbee3b59b8280e57124c2862bf05a43bd18a6c2',
    'witnesses/lifts/lift_P60_9_from_12_3.csv': '63eaca857a1b8fb5778edebecf68c1a4b608aa77963412579ad6eda58e6a8e39',
    'witnesses/lifts/lift_P63_10_from_7_3.csv': '3ede78927ccc9f16b36475ee847d54eb276bdb9987b455b8b78718f32c18ffb7',
    'witnesses/lifts/lift_P63_13_from_9_4.csv': '9d026bb1c3e78e7e1ea8630f06127de10e5ba225f13fd0658a8489f63ec3ae72',
    'witnesses/lifts/lift_P63_15_from_9_3.csv': 'b57405a5f5e9afc2fc4530e6849323d85bd4794c863589a724b02414dd7e9b6a',
    'witnesses/lifts/lift_P63_17_from_7_3.csv': '46c1a100ecb273cf59c1cd1e5af0fd877939f52d4bac6120231fee2551935dd8',
    'witnesses/lifts/lift_P63_19_from_7_2.csv': '2de03dee58ce1f68aa8e421b20d60cdbfc627b40d91e7bc1372aae27dc697c17',
    'witnesses/lifts/lift_P63_1_from_7_1.csv': '8fb270b3db4debe08fc27b9737c9b4ae04965157b10f9cbcbb6ca539f9a10aaf',
    'witnesses/lifts/lift_P63_20_from_9_2.csv': 'a96cf4410dfc0d53915586520c5324cc9b9d6e55d885dc974382bd1332037c17',
    'witnesses/lifts/lift_P63_22_from_9_4.csv': '8725219d5e40824253c17e3f831e2c38c95b69a56d599d850421eb743d23d9ec',
    'witnesses/lifts/lift_P63_26_from_7_2.csv': '828113b34fe05a29c0bdff065363e4fc7cc4d06d71d12c59535a5982c1ecd683',
    'witnesses/lifts/lift_P63_29_from_9_2.csv': '198e130edc760c54e7212f3fe32949d68554294f1f8a0a2bcd13f356dc25eeac',
    'witnesses/lifts/lift_P63_6_from_9_3.csv': '865a73e6e0842b7110727756dea4a6dbb09164a8e60dd3989c2d40a250674f9f',
    'witnesses/lifts/lift_P63_8_from_7_1.csv': '3c263b8bcfd64193b2474e270dd415b87737ec20c467c22e874840bf33e7a81d',
    'witnesses/lifts/lift_P70_13_from_10_3.csv': '2bc82d2cdb1b6419e201d8242faebc96e5d4f6abbff93b1de42aa833d85be456',
    'witnesses/lifts/lift_P70_1_from_10_1.csv': '7c2b6aacecd8d4daf770d11c7f6766bb5ce5b1d765c245426946ba2d2c311897',
    'witnesses/lifts/lift_P70_1_from_14_1.csv': '7de46306822a55fb401aac6040795ae4d49041f804588b8a515d2f98d3713aaa',
    'witnesses/lifts/lift_P70_22_from_10_2.csv': '1aec333d3fe4ebc5906b7502db5fd6c9638e5f9669a03d3cd2ee3e060142f813',
    'witnesses/lifts/lift_P70_27_from_10_3.csv': 'd843f56215ad797c23810f918cb0cb5abf02cfe9106d98f6b012993c56565ed9',
    'witnesses/lifts/lift_P70_29_from_10_1.csv': '44b01c59ead90f20bbd61acf6499de41c76e5a0d989e1d380fad8c7f1d10a164',
    'witnesses/lifts/lift_P70_29_from_14_1.csv': '09a0012cd0f98b9ae276f5a44cafa9d72d7a52c8997813be81736cb93a16b38e',
    'witnesses/lifts/lift_P70_34_from_10_4.csv': '2a24117ae4a720dfa87943ddfdbfab09a679a0256cb7171d7c6e6c23af5b3263',
    'witnesses/lifts/lift_P70_6_from_10_4.csv': '78b2be101e0b803390f2773e7c553ca1bd7c565a0c51c4ccd31e932fe8e365be',
    'witnesses/lifts/lift_P70_8_from_10_2.csv': '05f2db3c85b9989508f4cf8ea05c740062700bea3d4406b756552d168c36f27b',
    'witnesses/lifts/lift_P72_10_from_8_2.csv': 'dc9e16f608a74770adb185ed574b6e4affc298a59816fab434d28f7365ff9ea0',
    'witnesses/lifts/lift_P72_17_from_8_1.csv': 'e8b775a18c3e4133b90369538901ad62cc05e9108c21e52e03ae2c73e6406d7f',
    'witnesses/lifts/lift_P72_19_from_8_3.csv': 'a554c03c928b35b2d8ae4d19dfaab9f8a24742e8b508ae1a4b1415939f57a985',
    'witnesses/lifts/lift_P72_1_from_8_1.csv': '0c8ed494cde692e05eb6ff1e8a19b8aafb5b9597f1ae9154e37bbfed2849a357',
    'witnesses/lifts/lift_P72_26_from_8_2.csv': '47f13d8bfcd4af5a958a464f51b51ac740d66a57784cecae01b494fc225cf9ab',
    'witnesses/lifts/lift_P72_35_from_8_3.csv': '622410853152be92af9040e1c51d453cb83527834ebe21a37d25119ab68d32f6',
    'witnesses/lifts/lift_P75_1_from_5_1.csv': '790b866c1aaa64d4a6679f249ef0e4526e79b504554b4c953ec347e098b53837',
    'witnesses/lifts/lift_P77_13_from_11_2.csv': 'db415fbd05be43137c10e186cdcde3a017ac7565266954d38a02218fbc2666c6',
    'witnesses/lifts/lift_P77_15_from_11_4.csv': '22c27dd410c3d56f99210cae55fdc132f9153ff3ba60718fb36b42be9592129b',
    'witnesses/lifts/lift_P77_1_from_11_1.csv': '7dc09dbbae7cd95a983344417b741b14ff998067749d27f812535ca54510497f',
    'witnesses/lifts/lift_P77_20_from_11_2.csv': '32c598a82fcac2a6150460618365ffe8cdce3d72942c656ef3f8775168f49e57',
    'witnesses/lifts/lift_P77_27_from_11_5.csv': '70205e200aebea8a644f17937115fa7c98c03003b689d1f45a26a3f8fec9af3b',
    'witnesses/lifts/lift_P77_29_from_11_4.csv': '45289bae7a1d5c43931919526ad29f6e3fe38bd94f7e83170a8b625f5a85ae61',
    'witnesses/lifts/lift_P77_34_from_11_1.csv': '2501b4d9fe447a7b82aaf10af0f06151d6ab5494e3475992ff3e046d7dad8774',
    'witnesses/lifts/lift_P77_36_from_11_3.csv': '149da8df2f3ed4eaf10e05984531098ca2acf1fcf7e7f43a84cd479a3f18a1ad',
    'witnesses/lifts/lift_P77_6_from_11_5.csv': 'be550c6bf9654abaf87b18d1d7a4a89f05093dd5ceb54806ebf730bef3d51fa4',
    'witnesses/lifts/lift_P77_8_from_11_3.csv': 'ad708b5ec2da975b283c03aa7c7f3579a0e62fe6eab4da84d2745e50e530f091',
    'witnesses/lifts/lift_P84_13_from_12_1.csv': '36b6857ac42f1d13b40fdaba0b890b13a653061b202999502b0b0ecba8b28804',
    'witnesses/lifts/lift_P84_15_from_12_3.csv': '23ae3ce0f718fc03f47a2cbcbb2d4bee1de4d0b9ab79a47580e547eb7261e401',
    'witnesses/lifts/lift_P84_1_from_12_1.csv': '4fd4f4f26e6f522ae1465edc1f1715ce9f2429b1aff46886cb2387039f12b2cf',
    'witnesses/lifts/lift_P84_20_from_12_4.csv': '5ca3a005446ec47e4a4924d29224cd642c3ddd43853d3a667dd952b1733b7160',
    'witnesses/lifts/lift_P84_22_from_12_2.csv': '46fa9d773282eabdb5548cc2bdb9afa1d792c739b4d22f6af5d531acb19d6f71',
    'witnesses/lifts/lift_P84_27_from_12_3.csv': 'dab344ea1dd5ea154a9decdd49c61281113b030e4e15c65e62d65ddf384d8706',
    'witnesses/lifts/lift_P84_29_from_12_5.csv': 'e674f687709f62bce64478dc972b3e7275e67cc7bac982d9b052b90f17e50f55',
    'witnesses/lifts/lift_P84_34_from_12_2.csv': 'dec1bb4d106c5ab01e1f6eb2c8e5fcc466a3baa4fda7b399c10c9bf5b66f82b1',
    'witnesses/lifts/lift_P84_41_from_12_5.csv': '7ee931a2e61b25a88f8f793a0bdf3de9d662fc58266a0fcc85c7d285a2211ecd',
    'witnesses/lifts/lift_P84_8_from_12_4.csv': '027cc1dd6352ece2b1f265f7a3729982155022abbac6f413e736e46808f5f5ac',
    'witnesses/lifts/lift_P90_17_from_10_3.csv': '227c061e50452c4cad2c683920485d7531f72a749e86362a9bad1852944d4007',
    'witnesses/lifts/lift_P90_19_from_10_1.csv': 'f6f6e04577dd86fcddd0146019f5415cbeb25d50afec216d2bfc6ea9342b80e2',
    'witnesses/lifts/lift_P90_1_from_10_1.csv': 'bf21015724eaeb67ccbadc2df91cf7ae9efd3409f7f267938c53e939978bc3e7',
    'witnesses/lifts/lift_P90_1_from_6_1.csv': '7ce70319a286c448b3ffe65cd8292f275a6a96ad2216c4c818f3ac15571f15a1',
    'witnesses/lifts/lift_P90_26_from_10_4.csv': 'c54469e6c6fd057ee527aaa3baa16f449dafe8362bbb9a631c33a95b3cdbd8da',
    'witnesses/lifts/lift_P90_28_from_10_2.csv': '351d7066196206eb6bf23f4fb886410fc06b3697e594e13ad1832f7b8b06af11',
    'witnesses/lifts/lift_P90_37_from_10_3.csv': '71e45ed1eed750d645805aa0f14431771f84cfe0ae000a20eb6ffdfcec39c6e7',
    'witnesses/lifts/lift_P90_44_from_10_4.csv': 'e491f0405c260046c57291bb0c7a7a9277c869274e05fa0ad31d2de5385c581b',
    'witnesses/lifts/lift_P90_8_from_10_2.csv': '215384986c47095dfe64983277a19830f90fb064a4487d0cba19b27f744d8852',
    'witnesses/lifts/lift_P98_1_from_14_1.csv': '05baf073be2ff0d14eac048f74b7a78626b0d9cbed329d5833a326be43d6816b',
    'witnesses/lifts/lift_P99_10_from_11_1.csv': 'f4fcc1506a8d794d27c7e521134c5b112537578cca3dcd326838007c4f258a96',
    'witnesses/lifts/lift_P99_17_from_11_5.csv': 'cdd730e465ff1c8351bd5239265402a9a01d5c6d6c14bc11ecf4b0e4a8a40e54',
    'witnesses/lifts/lift_P99_19_from_11_3.csv': '9df9d333ef1e47d344e29caed2d6e41ab25e83d774368260143692e6465e5878',
    'witnesses/lifts/lift_P99_1_from_11_1.csv': '6bf19cfcdd791fc0fe74e75e9ab1ec1358a7675af050b15a3c09965d0236ab79',
    'witnesses/lifts/lift_P99_26_from_11_4.csv': 'fd6f717e05d8d848322ea3f36bfc0a4f98e3666a1781165e4b56def61dc32e16',
    'witnesses/lifts/lift_P99_28_from_11_5.csv': '9c1fdc9226edad997df5a5f76412a84c2897d085feb861a721276772a0ec12a5',
    'witnesses/lifts/lift_P99_35_from_11_2.csv': 'd4cf850208ec8dcc7c6ead595f03244f4d03e9f08d9cb3d24062912f43efac19',
    'witnesses/lifts/lift_P99_37_from_11_4.csv': '34f8f2ca08adefd3aa8d04999cbdfead0d1ceb9c5702219f6893af54285e38f7',
    'witnesses/lifts/lift_P99_46_from_11_2.csv': '4b64e812dd0a2a104a85d458ea7069d252bbf04967332c854336613dbb51c3a1',
    'witnesses/lifts/lift_P99_8_from_11_3.csv': '070fe0036e46a178e2dc0c41c8e08dd962077a8af38919f4f324d75fe18f92a4',
    'witnesses/lifts/lift_P9_1_from_3_1.csv': '062a7c794bfb4921d6dce2fbf9621fdf119581169ac6adb75d14175a8e6c0134',
    'witnesses/small_4_4.csv': 'e7f707abf7f955f7bd61774d91c39f98f7146ad471a9e2c7348ac94b102c41a4',
    'witnesses/small_5_4.csv': '559dc4265b0167c0024b557698848a8c1fe1ee031074404990341910877fcaef',
    'witnesses/small_6_4.csv': '8b45cc3dc238e6957fe73d855d93161017cba6519ef150f989a55a3a81ec9fb9',
}

_UNSIGNED_INT_RE = re.compile(r"\A(?:0|[1-9][0-9]*)\Z")
_SIGNED_INT_RE = re.compile(r"\A(?:0|-?[1-9][0-9]*)\Z")
_SHA256_LINE_RE = re.compile(r"\A([0-9a-f]{64})  ([^\n]+)\Z")
_HEX40_RE = re.compile(r"\A[0-9a-f]{40}\Z")
_HEX64_RE = re.compile(r"\A[0-9a-f]{64}\Z")
_HEX2_RE = re.compile(r"\A[0-9a-f]{2}\Z")
_HEX38_RE = re.compile(r"\A[0-9a-f]{38}\Z")
_PACK_FILE_RE = re.compile(r"\Apack-[0-9a-f]{40}\.(?:pack|idx|rev|bitmap|mtimes)\Z")
_COMMIT_GRAPH_FILE_RE = re.compile(r"\Agraph-[0-9a-f]{40}\.graph\Z")
_ORCID_RE = re.compile(r"\A[0-9]{4}-[0-9]{4}-[0-9]{4}-[0-9]{3}[0-9X]\Z")
_PNG_CHUNK_TYPE_RE = re.compile(rb"\A[A-Za-z]{4}\Z")
_JSON_INT_RE = re.compile(r"\A(?:0|-?[1-9][0-9]*)\Z")

_UNICODE_LINE_BREAKS = frozenset(
    {"\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029"}
)

_GIT_ALLOWED_TOP_FILES = frozenset(
    {
        "HEAD",
        "config",
        "description",
        "index",
        "packed-refs",
        "COMMIT_EDITMSG",
        "FETCH_HEAD",
        "ORIG_HEAD",
        "MERGE_HEAD",
        "AUTO_MERGE",
        "CHERRY_PICK_HEAD",
        "REVERT_HEAD",
        "shallow",
    }
)
_GIT_ALLOWED_TOP_DIRS = frozenset(
    {
        "objects",
        "refs",
        "hooks",
        "info",
        "logs",
        "branches",
        "rr-cache",
        "rebase-merge",
        "rebase-apply",
        "modules",
    }
)
_GIT_REQUIRED_TOP = frozenset({"HEAD", "config", "objects", "refs"})
_GIT_OBJECTS_INFO_FILES = frozenset(
    {"packs", "alternates", "http-alternates", "commit-graph"}
)
_GIT_OBJECTS_INFO_DIRS = frozenset({"commit-graphs"})

_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
_PNG_CRITICAL_CHUNKS = frozenset({b"IHDR", b"PLTE", b"IDAT", b"IEND"})
_PNG_COLOR_DEPTHS = {
    0: (1, frozenset({1, 2, 4, 8, 16})),
    2: (3, frozenset({8, 16})),
    3: (1, frozenset({1, 2, 4, 8})),
    4: (2, frozenset({8, 16})),
    6: (4, frozenset({8, 16})),
}
_ADAM7_PASSES = (
    (0, 0, 8, 8),
    (0, 4, 8, 8),
    (4, 0, 8, 4),
    (0, 2, 4, 4),
    (2, 0, 4, 2),
    (0, 1, 2, 2),
    (1, 0, 2, 1),
)

_ZENODO_TOP_KEYS = frozenset(
    {
        "title",
        "description",
        "upload_type",
        "license",
        "creators",
        "keywords",
        "related_identifiers",
    }
)
_ZENODO_CREATOR_KEYS = frozenset({"name", "affiliation", "orcid"})
_ZENODO_RELATED_KEYS = frozenset({"identifier", "relation", "scheme"})
_ZENODO_RELATIONS = frozenset(
    {"cites", "isSupplementTo", "isDerivedFrom", "references", "isDocumentedBy"}
)
_ZENODO_SCHEMES = frozenset({"doi", "arxiv", "url", "handle"})


def require(cond: object, msg: str) -> None:
    """Always-on runtime invariant check raising ValueError."""
    if type(msg) is not str:
        raise ValueError("require error message must be str")
    if not cond:
        raise ValueError(msg)


def require_int(
    value: object,
    name: str = "value",
    *,
    lo: int | None = None,
    hi: int | None = None,
) -> int:
    """Require an exact int (rejecting bool) within optional inclusive bounds."""
    if type(name) is not str:
        raise ValueError("parameter name must be str")
    if lo is not None and type(lo) is not int:
        raise ValueError("lo bound must be exact int or None")
    if hi is not None and type(hi) is not int:
        raise ValueError("hi bound must be exact int or None")
    if lo is not None and hi is not None and lo > hi:
        raise ValueError("lo bound exceeds hi bound")
    if type(value) is not int:
        raise ValueError(f"{name} must be an exact int")
    if lo is not None and value < lo:
        raise ValueError(f"{name} below minimum bound")
    if hi is not None and value > hi:
        raise ValueError(f"{name} above maximum bound")
    return value


def require_bool(value: object, name: str = "flag") -> bool:
    """Require an exact bool."""
    if type(name) is not str:
        raise ValueError("parameter name must be str")
    if type(value) is not bool:
        raise ValueError(f"{name} must be a bool")
    return value


def require_str(
    value: object,
    name: str = "value",
    *,
    non_empty: bool = False,
    max_len: int | None = None,
    allow_newlines: bool = False,
) -> str:
    """Require a clean str with no NUL, surrogates, or disallowed controls."""
    if type(name) is not str:
        raise ValueError("parameter name must be str")
    require_bool(non_empty, "non_empty")
    require_bool(allow_newlines, "allow_newlines")
    if max_len is not None:
        require_int(max_len, "max_len", lo=0)
    if type(value) is not str:
        raise ValueError(f"{name} must be a str")
    if non_empty and not value:
        raise ValueError(f"{name} must be non-empty")
    if max_len is not None and len(value) > max_len:
        raise ValueError(f"{name} exceeds maximum length")
    for ch in value:
        code = ord(ch)
        if code == 0 or 0xD800 <= code <= 0xDFFF:
            raise ValueError(f"{name} contains forbidden NUL or surrogate")
        if ch in _UNICODE_LINE_BREAKS:
            raise ValueError(f"{name} contains disallowed Unicode line break")
        if code == 0x7F or 0x80 <= code <= 0x9F:
            raise ValueError(f"{name} contains disallowed control character")
        if code < 0x20:
            if allow_newlines and ch == "\n":
                continue
            raise ValueError(f"{name} contains disallowed ASCII control character")
    return value


def parse_strict_int_token(
    token: object,
    name: str = "integer",
    *,
    lo: int | None = None,
    hi: int | None = None,
    max_digits: int = 18,
    allow_negative: bool = False,
) -> int:
    """Parse a canonical decimal integer token using fullmatch and digit limits."""
    if type(name) is not str:
        raise ValueError("parameter name must be str")
    require_int(max_digits, "max_digits", lo=1, hi=1000)
    require_bool(allow_negative, "allow_negative")
    if lo is not None and type(lo) is not int:
        raise ValueError("lo bound must be exact int or None")
    if hi is not None and type(hi) is not int:
        raise ValueError("hi bound must be exact int or None")
    if lo is not None and hi is not None and lo > hi:
        raise ValueError("lo bound exceeds hi bound")
    if type(token) is not str:
        raise ValueError(f"{name} token must be a str")
    pattern = _SIGNED_INT_RE if allow_negative else _UNSIGNED_INT_RE
    if pattern.fullmatch(token) is None:
        raise ValueError(f"invalid {name} format")
    digit_count = len(token) - (1 if token.startswith("-") else 0)
    if digit_count > max_digits:
        raise ValueError(f"{name} exceeds maximum digit count")
    val = int(token)
    if lo is not None and val < lo:
        raise ValueError(f"{name} below minimum bound")
    if hi is not None and val > hi:
        raise ValueError(f"{name} above maximum bound")
    return val


def python_subprocess_flags() -> list[str]:
    """Return Python CLI flags propagating -B and -O/-OO to child processes."""
    flags = ["-B"]
    opt = sys.flags.optimize
    if opt >= 2:
        flags.append("-OO")
    elif opt == 1:
        flags.append("-O")
    return flags


def is_git_component(name: str) -> bool:
    """Return True if a single path component matches .git under case/Unicode folding."""
    if type(name) is not str:
        raise ValueError("path component must be str")
    for form in ("NFC", "NFD", "NFKC"):
        if unicodedata.normalize(form, name).casefold() == ".git":
            return True
    return False


def _validate_raw_path_str(raw_path: object) -> str:
    if type(raw_path) is str:
        raw_str = raw_path
    elif isinstance(raw_path, Path):
        raw_str = str(raw_path)
    else:
        raise ValueError("path must be a str or pathlib.Path")
    require_str(raw_str, "path", non_empty=True, max_len=4096)
    return raw_str


def _walk_components_from_root(
    parts: list[str],
    *,
    allow_os_leading_symlinks: bool,
    must_exist: bool,
    expect_regular: bool,
    expect_dir: bool,
    forbid_git_components: bool,
) -> Path:
    cur = Path("/")
    total = len(parts)
    missing_started = False
    for idx, comp in enumerate(parts):
        is_last = idx == total - 1
        if comp == "":
            raise ValueError("empty path component is not allowed")
        if forbid_git_components and is_git_component(comp):
            raise ValueError("access to .git path component is forbidden")
        if comp == ".":
            if missing_started:
                raise ValueError("cannot traverse '.' through nonexistent path")
            st_cur = os.lstat(cur)
            if stat.S_ISLNK(st_cur.st_mode) or not stat.S_ISDIR(st_cur.st_mode):
                raise ValueError("'.' component requires an existing directory")
            continue
        if comp == "..":
            if missing_started:
                raise ValueError("cannot traverse '..' through nonexistent path")
            st_cur = os.lstat(cur)
            if stat.S_ISLNK(st_cur.st_mode) or not stat.S_ISDIR(st_cur.st_mode):
                raise ValueError("'..' component requires an existing directory")
            cur = cur.parent
            continue

        if not missing_started:
            st_cur = os.lstat(cur)
            if stat.S_ISLNK(st_cur.st_mode) or not stat.S_ISDIR(st_cur.st_mode):
                raise ValueError("cannot traverse through non-directory component")

        nxt = cur / comp
        if missing_started:
            cur = nxt
            continue

        try:
            st_nxt = os.lstat(nxt)
        except FileNotFoundError:
            if must_exist:
                raise ValueError(f"path does not exist: {nxt}") from None
            missing_started = True
            cur = nxt
            continue
        except OSError as exc:
            raise ValueError(f"unable to stat path component: {exc}") from exc

        if stat.S_ISLNK(st_nxt.st_mode):
            if (
                allow_os_leading_symlinks
                and sys.platform == "darwin"
                and cur == Path("/")
                and comp in ("tmp", "var", "etc")
            ):
                try:
                    target = os.readlink(nxt)
                except OSError as exc:
                    raise ValueError(f"unable to read OS symlink: {exc}") from exc
                if target in (f"private/{comp}", f"/private/{comp}"):
                    priv = Path("/private")
                    priv_st = os.lstat(priv)
                    if stat.S_ISLNK(priv_st.st_mode) or not stat.S_ISDIR(priv_st.st_mode):
                        raise ValueError("/private is not a real directory")
                    real_target = priv / comp
                    rt_st = os.lstat(real_target)
                    if stat.S_ISLNK(rt_st.st_mode) or not stat.S_ISDIR(rt_st.st_mode):
                        raise ValueError("OS symlink target is not a real directory")
                    cur = real_target
                    continue
            raise ValueError(f"symlink path component is not allowed: {nxt}")

        if not is_last:
            if not stat.S_ISDIR(st_nxt.st_mode):
                raise ValueError(f"non-directory path component: {nxt}")
            cur = nxt
            continue

        if expect_regular and not stat.S_ISREG(st_nxt.st_mode):
            raise ValueError(f"expected regular file: {nxt}")
        if expect_dir and not stat.S_ISDIR(st_nxt.st_mode):
            raise ValueError(f"expected directory: {nxt}")
        cur = nxt

    if not missing_started:
        st_final = os.lstat(cur)
        if stat.S_ISLNK(st_final.st_mode):
            raise ValueError(f"final path is a symlink: {cur}")
        if expect_regular and not stat.S_ISREG(st_final.st_mode):
            raise ValueError(f"expected regular file: {cur}")
        if expect_dir and not stat.S_ISDIR(st_final.st_mode):
            raise ValueError(f"expected directory: {cur}")
    return cur


def resolve_safe_path(
    raw_path: object,
    *,
    expect_regular: bool = False,
    expect_dir: bool = False,
    must_exist: bool = True,
    allow_os_leading_symlinks: bool = True,
    forbid_trailing_slash: bool = False,
    forbid_git_components: bool = False,
) -> Path:
    """Resolve a POSIX path by walking raw components and rejecting symlinks/traversal tricks."""
    require_bool(expect_regular, "expect_regular")
    require_bool(expect_dir, "expect_dir")
    require_bool(must_exist, "must_exist")
    require_bool(allow_os_leading_symlinks, "allow_os_leading_symlinks")
    require_bool(forbid_trailing_slash, "forbid_trailing_slash")
    require_bool(forbid_git_components, "forbid_git_components")
    if expect_regular and expect_dir:
        raise ValueError("expect_regular and expect_dir cannot both be True")

    raw_str = _validate_raw_path_str(raw_path)

    if expect_regular or forbid_trailing_slash:
        if raw_str.endswith("/"):
            raise ValueError("trailing '/' is not allowed on file path")
        if raw_str == "." or raw_str.endswith("/."):
            raise ValueError("trailing '/.' is not allowed on file path")
        if raw_str == ".." or raw_str.endswith("/.."):
            raise ValueError("trailing '/..' is not allowed on file path")

    if raw_str == "/":
        if expect_regular:
            raise ValueError("root directory is not a regular file")
        return Path("/")

    if raw_str.startswith("/"):
        trimmed = raw_str.rstrip("/") if not (expect_regular or forbid_trailing_slash) else raw_str
        if trimmed == "":
            return Path("/")
        raw_parts = trimmed[1:].split("/")
        return _walk_components_from_root(
            raw_parts,
            allow_os_leading_symlinks=allow_os_leading_symlinks,
            must_exist=must_exist,
            expect_regular=expect_regular,
            expect_dir=expect_dir,
            forbid_git_components=forbid_git_components,
        )

    cwd_str = os.getcwd()
    cwd_parts = [p for p in cwd_str.split("/") if p]
    cwd_resolved = _walk_components_from_root(
        cwd_parts,
        allow_os_leading_symlinks=allow_os_leading_symlinks,
        must_exist=True,
        expect_regular=False,
        expect_dir=True,
        forbid_git_components=False,
    )
    trimmed = raw_str.rstrip("/") if not (expect_regular or forbid_trailing_slash) else raw_str
    rel_parts = trimmed.split("/")
    base_parts = [p for p in str(cwd_resolved).split("/") if p]
    return _walk_components_from_root(
        base_parts + rel_parts,
        allow_os_leading_symlinks=allow_os_leading_symlinks,
        must_exist=must_exist,
        expect_regular=expect_regular,
        expect_dir=expect_dir,
        forbid_git_components=forbid_git_components,
    )


def read_regular_file_bytes(
    raw_path: object,
    *,
    bytes_cache: dict[Path, bytes] | None = None,
    max_bytes: int = MAX_FILE_BYTES,
    allow_os_leading_symlinks: bool = True,
) -> tuple[Path, bytes]:
    """Read a regular file non-blockingly with lstat/fstat inode binding and optional single-read cache."""
    require_int(max_bytes, "max_bytes", lo=1, hi=512 * 1024 * 1024)
    require_bool(allow_os_leading_symlinks, "allow_os_leading_symlinks")
    if bytes_cache is not None and type(bytes_cache) is not dict:
        raise ValueError("bytes_cache must be a dict or None")

    resolved = resolve_safe_path(
        raw_path,
        expect_regular=True,
        must_exist=True,
        allow_os_leading_symlinks=allow_os_leading_symlinks,
        forbid_trailing_slash=True,
    )

    if bytes_cache is not None and resolved in bytes_cache:
        cached = bytes_cache[resolved]
        if type(cached) is not bytes:
            raise ValueError("corrupted bytes_cache entry")
        return resolved, cached

    try:
        st_before = os.lstat(resolved)
    except OSError as exc:
        raise ValueError(f"cannot lstat file: {exc}") from exc

    if stat.S_ISLNK(st_before.st_mode) or not stat.S_ISREG(st_before.st_mode):
        raise ValueError(f"refusing to read non-regular file: {resolved}")
    if st_before.st_size > max_bytes:
        raise ValueError(f"file exceeds maximum byte limit: {resolved}")

    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    flags |= getattr(os, "O_CLOEXEC", 0)
    try:
        fd = os.open(resolved, flags)
    except OSError as exc:
        raise ValueError(f"cannot open regular file: {exc}") from exc

    try:
        st_after = os.fstat(fd)
        if not stat.S_ISREG(st_after.st_mode):
            raise ValueError(f"opened descriptor is not a regular file: {resolved}")
        if (st_after.st_dev, st_after.st_ino) != (st_before.st_dev, st_before.st_ino):
            raise ValueError(f"file changed between lstat and open: {resolved}")
        if st_after.st_size > max_bytes:
            raise ValueError(f"file exceeds maximum byte limit: {resolved}")

        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = os.read(fd, 65536)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise ValueError(f"file exceeded maximum byte limit during read: {resolved}")
            chunks.append(chunk)
        data = b"".join(chunks)
    finally:
        os.close(fd)

    if bytes_cache is not None:
        bytes_cache[resolved] = data
    return resolved, data


def decode_strict_utf8(
    raw: object,
    *,
    allow_crlf: bool = False,
    allow_tabs: bool = False,
) -> tuple[str, list[str]]:
    """Decode raw bytes as strict UTF-8 without BOM, NUL, controls, or Unicode line breaks."""
    require_bool(allow_crlf, "allow_crlf")
    require_bool(allow_tabs, "allow_tabs")
    if type(raw) is not bytes:
        raise ValueError("raw input must be bytes")
    if raw.startswith(b"\xef\xbb\xbf"):
        raise ValueError("UTF-8 BOM is not allowed")
    if b"\x00" in raw:
        raise ValueError("NUL byte is not allowed")
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError(f"invalid UTF-8: {exc}") from exc

    uses_crlf = False
    if not allow_crlf:
        if "\r" in text:
            raise ValueError("CR byte is not allowed (LF-only required)")
    elif "\r" in text:
        stripped = text.replace("\r\n", "")
        if "\r" in stripped or "\n" in stripped:
            raise ValueError("mixed or bare CR/LF line endings are not allowed")
        uses_crlf = True

    for ch in text:
        code = ord(ch)
        if 0xD800 <= code <= 0xDFFF:
            raise ValueError("surrogate code point is not allowed")
        if ch in _UNICODE_LINE_BREAKS:
            raise ValueError("Unicode line break is not allowed")
        if code == 0x7F or 0x80 <= code <= 0x9F:
            raise ValueError("C1/DEL control character is not allowed")
        if code < 0x20:
            if ch == "\n":
                continue
            if uses_crlf and ch == "\r":
                continue
            if allow_tabs and ch == "\t":
                continue
            raise ValueError("disallowed ASCII control character")

    if not text:
        return text, []
    if uses_crlf:
        body = text[:-2] if text.endswith("\r\n") else text
        return text, body.split("\r\n")
    body = text[:-1] if text.endswith("\n") else text
    return text, body.split("\n")


def parse_strict_csv_bytes(
    raw: object,
    *,
    allow_crlf: bool = False,
) -> list[list[str]]:
    """Parse raw CSV bytes strictly without .splitlines() or multiline fields."""
    text, _ = decode_strict_utf8(raw, allow_crlf=allow_crlf, allow_tabs=False)
    try:
        rows = list(csv.reader(io.StringIO(text, newline=""), strict=True))
    except csv.Error as exc:
        raise ValueError(f"invalid CSV syntax: {exc}") from exc
    for row in rows:
        for cell in row:
            if "\n" in cell or "\r" in cell:
                raise ValueError("multiline CSV field is not allowed")
    return rows


def _reject_json_constant(token: str) -> object:
    raise ValueError(f"non-standard JSON constant is not allowed: {token}")


def _parse_strict_json_int(token: str) -> int:
    if _JSON_INT_RE.fullmatch(token) is None:
        raise ValueError("invalid JSON integer token")
    if token.startswith("-0"):
        raise ValueError("negative zero integer is not allowed")
    digit_count = len(token) - (1 if token.startswith("-") else 0)
    if digit_count > 100:
        raise ValueError("JSON integer exceeds digit limit")
    return int(token)


def _parse_strict_json_float(token: str) -> float:
    if len(token) > 128:
        raise ValueError("JSON float token exceeds length limit")
    val = float(token)
    if math.isnan(val) or math.isinf(val):
        raise ValueError("non-finite or overflowing JSON float is not allowed")
    if val == 0.0:
        if token.startswith("-") or math.copysign(1.0, val) < 0.0:
            raise ValueError("negative zero float is not allowed")
        mantissa = token.lower().split("e", 1)[0]
        if any(ch in "123456789" for ch in mantissa):
            raise ValueError("JSON float underflow to zero is not allowed")
    return val


def _reject_duplicate_json_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    obj: dict[str, object] = {}
    for key, val in pairs:
        require_str(key, "JSON key")
        if key in obj:
            raise ValueError(f"duplicate JSON key: {key!r}")
        obj[key] = val
    return obj


def _validate_json_tree(node: object, depth: int = 0) -> None:
    require_int(depth, "depth", lo=0)
    if depth > 64:
        raise ValueError("JSON nesting depth exceeded")
    if node is None or type(node) is bool or type(node) is int or type(node) is float:
        return
    if type(node) is str:
        require_str(node, "JSON string", allow_newlines=False)
        return
    if type(node) is list:
        for item in node:
            _validate_json_tree(item, depth + 1)
        return
    if type(node) is dict:
        for k, v in node.items():
            require_str(k, "JSON key", allow_newlines=False)
            _validate_json_tree(v, depth + 1)
        return
    raise ValueError("unexpected JSON node type")


def loads_strict_json(raw_or_text: object) -> object:
    """Single hooked strict JSON parser rejecting NaN, Inf, -0, underflow, overflow, and duplicate keys."""
    if type(raw_or_text) is bytes:
        text, _ = decode_strict_utf8(raw_or_text, allow_crlf=False, allow_tabs=False)
    elif type(raw_or_text) is str:
        text, _ = decode_strict_utf8(
            raw_or_text.encode("utf-8", errors="strict"), allow_crlf=False, allow_tabs=False
        )
    else:
        raise ValueError("JSON input must be bytes or str")
    try:
        parsed = json.loads(
            text,
            parse_constant=_reject_json_constant,
            parse_float=_parse_strict_json_float,
            parse_int=_parse_strict_json_int,
            object_pairs_hook=_reject_duplicate_json_keys,
        )
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc}") from exc
    _validate_json_tree(parsed)
    return parsed


def dumps_strict_json(obj: object) -> str:
    """Serialize JSON strictly with allow_nan=False."""
    return json.dumps(obj, allow_nan=False, ensure_ascii=True, indent=2)


def validate_orcid(orcid: object) -> str:
    """Validate an ASCII ORCID identifier and its ISO 7064 MOD 11-2 check digit."""
    text = require_str(orcid, "orcid", non_empty=True, max_len=19)
    if _ORCID_RE.fullmatch(text) is None:
        raise ValueError("ORCID does not match canonical ASCII format")
    digits = text.replace("-", "")
    total = 0
    for ch in digits[:-1]:
        total = (total + int(ch)) * 2
    remainder = total % 11
    result = (12 - remainder) % 11
    expected = "X" if result == 10 else str(result)
    if digits[-1] != expected:
        raise ValueError("ORCID ISO 7064 MOD 11-2 checksum failed")
    return text


def validate_zenodo_json_bytes(raw: object) -> dict[str, object]:
    """Validate .zenodo.json against a closed schema with ORCID checksum verification."""
    data = loads_strict_json(raw)
    if type(data) is not dict:
        raise ValueError(".zenodo.json root must be a JSON object")
    if set(data.keys()) != _ZENODO_TOP_KEYS:
        raise ValueError(".zenodo.json keys do not match closed schema")

    require_str(data["title"], "title", non_empty=True, max_len=512)
    require_str(data["description"], "description", non_empty=True, max_len=8192)
    if data["upload_type"] != "software":
        raise ValueError(".zenodo.json upload_type must be 'software'")
    if data["license"] != "MIT":
        raise ValueError(".zenodo.json license must be 'MIT'")

    creators = data["creators"]
    if type(creators) is not list or not creators:
        raise ValueError(".zenodo.json creators must be a non-empty list")
    for idx, creator in enumerate(creators):
        if type(creator) is not dict or set(creator.keys()) != _ZENODO_CREATOR_KEYS:
            raise ValueError(".zenodo.json creator object does not match closed schema")
        require_str(creator["name"], "creator.name", non_empty=True, max_len=256)
        require_str(creator["affiliation"], "creator.affiliation", non_empty=True, max_len=256)
        validate_orcid(creator["orcid"])
        if idx == 0:
            if creator["name"] != "Lyle, Wayde":
                raise ValueError(".zenodo.json primary creator name mismatch")
            if creator["orcid"] != "0009-0002-3379-4540":
                raise ValueError(".zenodo.json primary creator ORCID mismatch")

    keywords = data["keywords"]
    if type(keywords) is not list or not keywords:
        raise ValueError(".zenodo.json keywords must be a non-empty list")
    seen_kw: set[str] = set()
    for kw in keywords:
        kw_s = require_str(kw, "keyword", non_empty=True, max_len=128)
        if kw_s in seen_kw:
            raise ValueError(".zenodo.json duplicate keyword")
        seen_kw.add(kw_s)

    rel_ids = data["related_identifiers"]
    if type(rel_ids) is not list or not rel_ids:
        raise ValueError(".zenodo.json related_identifiers must be a non-empty list")
    for rel in rel_ids:
        if type(rel) is not dict or set(rel.keys()) != _ZENODO_RELATED_KEYS:
            raise ValueError(".zenodo.json related_identifier does not match closed schema")
        require_str(rel["identifier"], "related.identifier", non_empty=True, max_len=256)
        if rel["relation"] not in _ZENODO_RELATIONS:
            raise ValueError(".zenodo.json invalid related_identifier relation")
        if rel["scheme"] not in _ZENODO_SCHEMES:
            raise ValueError(".zenodo.json invalid related_identifier scheme")

    return data


def _paeth_predictor(a: int, b: int, c: int) -> int:
    require_int(a, "a")
    require_int(b, "b")
    require_int(c, "c")
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def _unfilter_scanlines(
    raw_scanlines: bytes,
    offset: int,
    width: int,
    height: int,
    channels: int,
    bit_depth: int,
    palette_len: int | None,
) -> int:
    require_int(offset, "offset")
    require_int(width, "width")
    require_int(height, "height")
    require_int(channels, "channels")
    require_int(bit_depth, "bit_depth")
    if offset < 0 or width < 1 or height < 1 or channels < 1 or bit_depth < 1:
        raise ValueError("PNG scanline geometry parameters out of range")
    if palette_len is not None:
        require_int(palette_len, "palette_len")
        if palette_len < 1:
            raise ValueError("PNG palette_len must be positive")
    bpp = max(1, (channels * bit_depth + 7) // 8)
    row_bytes = (width * channels * bit_depth + 7) // 8
    prev = bytearray(row_bytes)
    pos = offset
    for _ in range(height):
        ftype = raw_scanlines[pos]
        pos += 1
        row = bytearray(raw_scanlines[pos : pos + row_bytes])
        pos += row_bytes
        if ftype == 0:
            pass
        elif ftype == 1:
            for i in range(bpp, row_bytes):
                row[i] = (row[i] + row[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(row_bytes):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(row_bytes):
                left = row[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(row_bytes):
                left = row[i - bpp] if i >= bpp else 0
                up = prev[i]
                up_left = prev[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + _paeth_predictor(left, up, up_left)) & 0xFF
        else:
            raise ValueError(f"invalid PNG scanline filter type: {ftype}")

        if palette_len is not None:
            if bit_depth == 8:
                for px in range(width):
                    if row[px] >= palette_len:
                        raise ValueError("PNG palette index out of bounds")
            else:
                pixels_per_byte = 8 // bit_depth
                mask = (1 << bit_depth) - 1
                px = 0
                for byte_val in row:
                    for shift_idx in range(pixels_per_byte):
                        if px >= width:
                            break
                        shift = 8 - bit_depth * (shift_idx + 1)
                        idx_val = (byte_val >> shift) & mask
                        if idx_val >= palette_len:
                            raise ValueError("PNG palette index out of bounds")
                        px += 1
        prev = row
    return pos


def validate_png_bytes(raw: object, *, require_pillow: bool = True) -> dict[str, object]:
    """Validate PNG structure, CRCs, unknown critical chunks, zlib, scanlines, palette bounds, and Pillow."""
    require_bool(require_pillow, "require_pillow")
    if type(raw) is not bytes:
        raise ValueError("PNG input must be bytes")
    if len(raw) < 8 + 25 + 12:
        raise ValueError("PNG data too short")
    if raw[:8] != _PNG_SIGNATURE:
        raise ValueError("invalid PNG signature")

    pos = 8
    total_len = len(raw)
    ihdr_data: bytes | None = None
    plte_data: bytes | None = None
    trns_data: bytes | None = None
    trns_before_plte = False
    idat_parts: list[bytes] = []
    seen_idat = False
    idat_closed = False
    seen_iend = False

    while pos < total_len:
        if pos + 12 > total_len:
            raise ValueError("truncated PNG chunk header")
        length, ctype = struct.unpack(">I4s", raw[pos : pos + 8])
        if length > 0x7FFFFFFF or pos + 12 + length > total_len:
            raise ValueError("PNG chunk length out of bounds")
        if _PNG_CHUNK_TYPE_RE.fullmatch(ctype) is None:
            raise ValueError("invalid PNG chunk type bytes")
        data = raw[pos + 8 : pos + 8 + length]
        (crc_stored,) = struct.unpack(">I", raw[pos + 8 + length : pos + 12 + length])
        crc_calc = zlib.crc32(ctype + data) & 0xFFFFFFFF
        if crc_stored != crc_calc:
            raise ValueError(f"PNG CRC mismatch in chunk {ctype!r}")
        pos += 12 + length

        if ctype not in _PNG_CRITICAL_CHUNKS:
            if (ctype[0] & 0x20) == 0:
                raise ValueError(f"unknown critical PNG chunk: {ctype!r}")

        if ihdr_data is None:
            if ctype != b"IHDR" or length != 13:
                raise ValueError("first PNG chunk must be 13-byte IHDR")
            ihdr_data = data
            continue

        if seen_iend:
            raise ValueError("trailing PNG chunk after IEND")

        if ctype == b"IHDR":
            raise ValueError("duplicate IHDR chunk")

        if ctype == b"IDAT":
            if idat_closed:
                raise ValueError("non-contiguous IDAT chunks")
            seen_idat = True
            idat_parts.append(data)
            continue

        if seen_idat:
            idat_closed = True

        if ctype == b"PLTE":
            if plte_data is not None:
                raise ValueError("duplicate PLTE chunk")
            if seen_idat:
                raise ValueError("PLTE chunk after IDAT")
            if length == 0 or length > 768 or length % 3 != 0:
                raise ValueError("invalid PLTE chunk length")
            plte_data = data
        elif ctype == b"tRNS":
            if trns_data is not None:
                raise ValueError("duplicate tRNS chunk")
            if seen_idat:
                raise ValueError("tRNS chunk after IDAT")
            trns_before_plte = plte_data is None
            trns_data = data
        elif ctype == b"IEND":
            if length != 0:
                raise ValueError("IEND chunk must have zero length")
            if pos != total_len:
                raise ValueError("trailing bytes after PNG IEND")
            seen_iend = True

    if ihdr_data is None or not seen_iend or not idat_parts:
        raise ValueError("PNG missing required IHDR, IDAT, or IEND chunk")

    width, height, bit_depth, color_type, compression, filter_method, interlace = struct.unpack(
        ">IIBBBBB", ihdr_data
    )
    if width < 1 or width > MAX_PNG_DIMENSION or height < 1 or height > MAX_PNG_DIMENSION:
        raise ValueError("PNG dimensions out of allowed range")
    if width * height > MAX_PNG_PIXELS:
        raise ValueError("PNG pixel count exceeds limit")
    if compression != 0 or filter_method != 0 or interlace not in (0, 1):
        raise ValueError("unsupported PNG compression, filter, or interlace method")
    if color_type not in _PNG_COLOR_DEPTHS:
        raise ValueError("invalid PNG color type")
    channels, allowed_depths = _PNG_COLOR_DEPTHS[color_type]
    if bit_depth not in allowed_depths:
        raise ValueError("invalid PNG bit depth for color type")

    palette_len: int | None = None
    if plte_data is not None and trns_data is not None and trns_before_plte:
        raise ValueError("tRNS chunk before PLTE")
    if color_type == 3:
        if plte_data is None:
            raise ValueError("indexed PNG missing PLTE chunk")
        palette_len = len(plte_data) // 3
        if palette_len > (1 << bit_depth):
            raise ValueError("PLTE palette exceeds bit depth")
        if trns_data is not None and len(trns_data) > palette_len:
            raise ValueError("tRNS exceeds PLTE palette length")
    else:
        if color_type in (0, 4) and plte_data is not None:
            raise ValueError("grayscale PNG must not contain PLTE chunk")
        if trns_data is not None:
            max_sample = (1 << bit_depth) - 1
            if color_type == 0:
                if len(trns_data) != 2:
                    raise ValueError("grayscale PNG tRNS chunk must have length 2")
                (gray_val,) = struct.unpack(">H", trns_data)
                if gray_val > max_sample:
                    raise ValueError("grayscale PNG tRNS sample exceeds bit depth")
            elif color_type == 2:
                if len(trns_data) != 6:
                    raise ValueError("RGB PNG tRNS chunk must have length 6")
                r_val, g_val, b_val = struct.unpack(">HHH", trns_data)
                if r_val > max_sample or g_val > max_sample or b_val > max_sample:
                    raise ValueError("RGB PNG tRNS sample exceeds bit depth")
            else:
                raise ValueError("tRNS chunk forbidden for PNG color types with alpha channel")

    if interlace == 0:
        row_bytes = (width * channels * bit_depth + 7) // 8
        expected_size = height * (1 + row_bytes)
    else:
        expected_size = 0
        for sr, sc, ri, ci in _ADAM7_PASSES:
            pw = (width - sc + ci - 1) // ci if width > sc else 0
            ph = (height - sr + ri - 1) // ri if height > sr else 0
            if pw > 0 and ph > 0:
                rb = (pw * channels * bit_depth + 7) // 8
                expected_size += ph * (1 + rb)

    decomp = zlib.decompressobj()
    try:
        decompressed = decomp.decompress(b"".join(idat_parts), expected_size + 1)
        tail = decomp.flush()
    except zlib.error as exc:
        raise ValueError(f"invalid PNG zlib stream: {exc}") from exc
    if tail:
        decompressed += tail
    if not decomp.eof or decomp.unused_data:
        raise ValueError("incomplete or trailing data in PNG zlib stream")
    if len(decompressed) != expected_size:
        raise ValueError("decompressed PNG scanline length mismatch")

    if interlace == 0:
        end_pos = _unfilter_scanlines(
            decompressed, 0, width, height, channels, bit_depth, palette_len
        )
    else:
        end_pos = 0
        for sr, sc, ri, ci in _ADAM7_PASSES:
            pw = (width - sc + ci - 1) // ci if width > sc else 0
            ph = (height - sr + ri - 1) // ri if height > sr else 0
            if pw > 0 and ph > 0:
                end_pos = _unfilter_scanlines(
                    decompressed, end_pos, pw, ph, channels, bit_depth, palette_len
                )
    if end_pos != expected_size:
        raise ValueError("scanline decoding did not consume exact payload")

    pil_mode: str | None = None
    if require_pillow:
        try:
            from PIL import Image
        except ImportError as exc:
            raise ValueError("Pillow is required for PNG verification") from exc
        try:
            with Image.open(io.BytesIO(raw)) as img_verify:
                img_verify.verify()
            with Image.open(io.BytesIO(raw)) as img_load:
                img_load.load()
                if img_load.size != (width, height):
                    raise ValueError("Pillow image dimensions disagree with IHDR")
                pil_mode = img_load.mode
        except ValueError:
            raise
        except Exception as exc:
            raise ValueError(f"Pillow PNG verification failed: {exc}") from exc

    return {
        "width": width,
        "height": height,
        "bit_depth": bit_depth,
        "color_type": color_type,
        "mode": pil_mode,
    }


def validate_git_ref_name(refname: object, *, require_refs_prefix: bool = True) -> str:
    """Validate a Git reference name strictly against check-ref-format rules."""
    require_bool(require_refs_prefix, "require_refs_prefix")
    ref = require_str(refname, "git_ref", non_empty=True, max_len=512)
    if not ref.isascii():
        raise ValueError("non-ASCII git ref name is not allowed")
    if require_refs_prefix and not ref.startswith("refs/"):
        raise ValueError("git ref name must start with 'refs/'")
    if ref == "@" or ref.startswith("/") or ref.endswith("/") or "//" in ref:
        raise ValueError("invalid slashes in git ref name")
    if ref.endswith(".") or ref.endswith(".lock"):
        raise ValueError("git ref name must not end with '.' or '.lock'")
    if ".." in ref or "@{" in ref:
        raise ValueError("disallowed sequence in git ref name")
    for bad in (" ", "~", "^", ":", "?", "*", "[", "\\"):
        if bad in ref:
            raise ValueError("disallowed character in git ref name")
    parts = ref.split("/")
    for comp in parts:
        if not comp or comp.startswith(".") or comp.endswith(".") or comp.endswith(".lock"):
            raise ValueError("invalid component in git ref name")
    return ref


def _raise_walk_error(exc: OSError) -> None:
    raise ValueError(f"directory walk error: {exc}") from exc


def validate_git_dir(repo_root: Path) -> None:
    """Validate .git structure, HEAD, config, objects, loose refs, and reject symlinks or .py files."""
    root = resolve_safe_path(repo_root, expect_dir=True, must_exist=True)
    git_dir = root / ".git"
    try:
        st_git = os.lstat(git_dir)
    except OSError as exc:
        raise ValueError(f"missing or inaccessible .git directory: {exc}") from exc
    if stat.S_ISLNK(st_git.st_mode) or not stat.S_ISDIR(st_git.st_mode):
        raise ValueError(".git must be a real directory, not a symlink or file")

    try:
        top_names = set(os.listdir(git_dir))
    except OSError as exc:
        raise ValueError(f"unable to list .git directory: {exc}") from exc

    missing_top = _GIT_REQUIRED_TOP - top_names
    if missing_top:
        raise ValueError(f".git missing required entries: {sorted(missing_top)}")

    for name in sorted(top_names):
        entry = git_dir / name
        st_e = os.lstat(entry)
        if stat.S_ISLNK(st_e.st_mode):
            raise ValueError(f"symlink inside .git is forbidden: {name}")
        if name in _GIT_ALLOWED_TOP_FILES:
            if not stat.S_ISREG(st_e.st_mode):
                raise ValueError(f".git/{name} must be a regular file")
        elif name in _GIT_ALLOWED_TOP_DIRS:
            if not stat.S_ISDIR(st_e.st_mode):
                raise ValueError(f".git/{name} must be a directory")
        else:
            raise ValueError(f"disallowed top-level .git entry: {name}")

    # Exhaustive walk rejecting symlinks, non-regular files, unreadable subtrees, and .py artifacts.
    for dirpath, dirnames, filenames in os.walk(
        git_dir, topdown=True, followlinks=False, onerror=_raise_walk_error
    ):
        base = Path(dirpath)
        for dname in dirnames:
            low = dname.lower()
            if low == "__pycache__":
                raise ValueError("bytecode cache inside .git is forbidden")
            st_d = os.lstat(base / dname)
            if stat.S_ISLNK(st_d.st_mode) or not stat.S_ISDIR(st_d.st_mode):
                raise ValueError(f"non-directory or symlink inside .git: {dname}")
        for fname in filenames:
            low = fname.lower()
            if low.endswith((".py", ".pyc", ".pyo")):
                raise ValueError(f"Python file inside .git is forbidden: {fname}")
            st_f = os.lstat(base / fname)
            if stat.S_ISLNK(st_f.st_mode) or not stat.S_ISREG(st_f.st_mode):
                raise ValueError(f"non-regular file or symlink inside .git: {fname}")

    # Validate HEAD.
    _, head_raw = read_regular_file_bytes(git_dir / "HEAD")
    _, head_lines = decode_strict_utf8(head_raw, allow_crlf=False)
    if len(head_lines) != 1 or not head_lines[0]:
        raise ValueError(".git/HEAD must be a single non-empty line")
    head_line = head_lines[0]
    if head_line.startswith("ref: "):
        validate_git_ref_name(head_line[5:], require_refs_prefix=True)
    elif _HEX40_RE.fullmatch(head_line) is None and _HEX64_RE.fullmatch(head_line) is None:
        raise ValueError("invalid .git/HEAD content")

    # Validate config has [core].
    _, cfg_raw = read_regular_file_bytes(git_dir / "config")
    _, cfg_lines = decode_strict_utf8(cfg_raw, allow_crlf=False, allow_tabs=True)
    if not any(line.strip() == "[core]" for line in cfg_lines):
        raise ValueError(".git/config missing [core] section")

    # Validate .git/objects/.
    objects_dir = git_dir / "objects"
    for name in sorted(os.listdir(objects_dir)):
        entry = objects_dir / name
        st_e = os.lstat(entry)
        if stat.S_ISLNK(st_e.st_mode) or not stat.S_ISDIR(st_e.st_mode):
            raise ValueError(f"unexpected non-directory in .git/objects: {name}")
        if name == "info":
            for iname in sorted(os.listdir(entry)):
                ipath = entry / iname
                st_i = os.lstat(ipath)
                if stat.S_ISLNK(st_i.st_mode):
                    raise ValueError(f"symlink in .git/objects/info: {iname}")
                if iname in _GIT_OBJECTS_INFO_FILES:
                    if not stat.S_ISREG(st_i.st_mode):
                        raise ValueError(f".git/objects/info/{iname} must be regular file")
                elif iname in _GIT_OBJECTS_INFO_DIRS:
                    if not stat.S_ISDIR(st_i.st_mode):
                        raise ValueError(f".git/objects/info/{iname} must be directory")
                    for cg_name in sorted(os.listdir(ipath)):
                        st_cg = os.lstat(ipath / cg_name)
                        if stat.S_ISLNK(st_cg.st_mode) or not stat.S_ISREG(st_cg.st_mode):
                            raise ValueError("invalid entry in .git/objects/info/commit-graphs")
                        if (
                            cg_name != "commit-graph-chain"
                            and _COMMIT_GRAPH_FILE_RE.fullmatch(cg_name) is None
                        ):
                            raise ValueError(f"disallowed commit-graph entry: {cg_name}")
                else:
                    raise ValueError(f"disallowed file in .git/objects/info: {iname}")
        elif name == "pack":
            for pname in sorted(os.listdir(entry)):
                ppath = entry / pname
                st_p = os.lstat(ppath)
                if stat.S_ISLNK(st_p.st_mode) or not stat.S_ISREG(st_p.st_mode):
                    raise ValueError(f"non-regular entry in .git/objects/pack: {pname}")
                if pname != "multi-pack-index" and _PACK_FILE_RE.fullmatch(pname) is None:
                    raise ValueError(f"disallowed file in .git/objects/pack: {pname}")
        elif _HEX2_RE.fullmatch(name) is not None:
            for oname in sorted(os.listdir(entry)):
                opath = entry / oname
                st_o = os.lstat(opath)
                if stat.S_ISLNK(st_o.st_mode) or not stat.S_ISREG(st_o.st_mode):
                    raise ValueError(f"non-regular entry in .git/objects/{name}: {oname}")
                if _HEX38_RE.fullmatch(oname) is None:
                    raise ValueError(f"invalid loose object name in .git/objects/{name}: {oname}")
        else:
            raise ValueError(f"disallowed directory in .git/objects: {name}")

    # Validate every loose ref beneath .git/refs/.
    refs_dir = git_dir / "refs"
    for dirpath, dirnames, filenames in os.walk(
        refs_dir, topdown=True, followlinks=False, onerror=_raise_walk_error
    ):
        base = Path(dirpath)
        for dname in dirnames:
            rel_dir = "refs/" + (base / dname).relative_to(refs_dir).as_posix()
            validate_git_ref_name(rel_dir, require_refs_prefix=True)
        for fname in filenames:
            fpath = base / fname
            rel_ref = "refs/" + fpath.relative_to(refs_dir).as_posix()
            validate_git_ref_name(rel_ref, require_refs_prefix=True)
            _, ref_raw = read_regular_file_bytes(fpath)
            _, ref_lines = decode_strict_utf8(ref_raw, allow_crlf=False)
            if len(ref_lines) != 1 or not ref_lines[0]:
                raise ValueError(f"invalid loose ref content: {rel_ref}")
            val = ref_lines[0]
            if val.startswith("ref: "):
                validate_git_ref_name(val[5:], require_refs_prefix=True)
            elif _HEX40_RE.fullmatch(val) is None and _HEX64_RE.fullmatch(val) is None:
                raise ValueError(f"invalid loose ref target: {rel_ref}")


def expected_repo_files() -> frozenset[str]:
    """Return the exact closed set of tracked repository files excluding the manifest."""
    if not IMMUTABLE_RELEASE_SHA256:
        raise ValueError("IMMUTABLE_RELEASE_SHA256 table is empty")
    return frozenset(IMMUTABLE_RELEASE_SHA256.keys()) | EXPECTED_PYTHON_SCRIPTS


def scan_repository_inventory(repo_root: Path) -> None:
    """Fail-closed zero-exclusion recursive inventory check of the repository."""
    root = resolve_safe_path(repo_root, expect_dir=True, must_exist=True)
    expected_files = expected_repo_files() | {MANIFEST_NAME}
    discovered_files: set[str] = set()
    discovered_dirs: set[str] = set()

    for dirpath, dirnames, filenames in os.walk(
        root, topdown=True, followlinks=False, onerror=_raise_walk_error
    ):
        base = Path(dirpath)
        rel_base = base.relative_to(root)
        keep_dirs: list[str] = []
        for dname in sorted(dirnames):
            dpath = base / dname
            st_d = os.lstat(dpath)
            if stat.S_ISLNK(st_d.st_mode):
                raise ValueError(f"symlink directory in repository is forbidden: {dpath}")
            if not stat.S_ISDIR(st_d.st_mode):
                raise ValueError(f"non-directory entry in directory list: {dpath}")
            if rel_base == Path(".") and dname == ".git":
                continue
            rel_d = dpath.relative_to(root).as_posix()
            if rel_d not in EXPECTED_REPO_DIRS:
                raise ValueError(f"unexpected directory in repository: {rel_d}")
            discovered_dirs.add(rel_d)
            keep_dirs.append(dname)
        dirnames[:] = keep_dirs

        for fname in sorted(filenames):
            fpath = base / fname
            st_f = os.lstat(fpath)
            if stat.S_ISLNK(st_f.st_mode) or not stat.S_ISREG(st_f.st_mode):
                raise ValueError(f"non-regular file or symlink in repository: {fpath}")
            rel_f = fpath.relative_to(root).as_posix()
            if rel_f not in expected_files:
                raise ValueError(f"unexpected or untracked file in repository: {rel_f}")
            discovered_files.add(rel_f)

    missing_dirs = EXPECTED_REPO_DIRS - discovered_dirs
    if missing_dirs:
        raise ValueError(f"missing expected repository directories: {sorted(missing_dirs)}")
    missing_files = expected_files - discovered_files
    if missing_files:
        raise ValueError(f"missing expected repository files: {sorted(missing_files)}")


def validate_sha256sums_and_immutable(
    repo_root: Path,
    *,
    bytes_cache: dict[Path, bytes] | None = None,
) -> dict[str, str]:
    """Verify sorted LF-only SHA256SUMS.txt and pinned IMMUTABLE_RELEASE_SHA256 digests."""
    root = resolve_safe_path(repo_root, expect_dir=True, must_exist=True)
    cache = bytes_cache if bytes_cache is not None else {}
    _, manifest_raw = read_regular_file_bytes(root / MANIFEST_NAME, bytes_cache=cache)
    manifest_text, manifest_lines = decode_strict_utf8(manifest_raw, allow_crlf=False)
    if not manifest_text.endswith("\n") or not manifest_lines:
        raise ValueError("SHA256SUMS.txt must be non-empty and LF-terminated")

    manifest_map: dict[str, str] = {}
    ordered_paths: list[str] = []
    for line in manifest_lines:
        m = _SHA256_LINE_RE.fullmatch(line)
        if m is None:
            raise ValueError("malformed line in SHA256SUMS.txt")
        hex_digest, rel_path = m.group(1), m.group(2)
        if rel_path == MANIFEST_NAME:
            raise ValueError("SHA256SUMS.txt must not list itself")
        if rel_path in manifest_map:
            raise ValueError(f"duplicate entry in SHA256SUMS.txt: {rel_path}")
        manifest_map[rel_path] = hex_digest
        ordered_paths.append(rel_path)

    if ordered_paths != sorted(ordered_paths):
        raise ValueError("SHA256SUMS.txt entries are not strictly sorted")

    expected = expected_repo_files()
    if set(manifest_map.keys()) != expected:
        raise ValueError("SHA256SUMS.txt does not match expected tracked file set")

    for rel_path, expected_hex in manifest_map.items():
        _, data = read_regular_file_bytes(root / rel_path, bytes_cache=cache)
        actual_hex = hashlib.sha256(data).hexdigest()
        if actual_hex != expected_hex:
            raise ValueError(f"SHA-256 mismatch for {rel_path}")

    for rel_path, pinned_hex in IMMUTABLE_RELEASE_SHA256.items():
        _, data = read_regular_file_bytes(root / rel_path, bytes_cache=cache)
        actual_hex = hashlib.sha256(data).hexdigest()
        if actual_hex != pinned_hex:
            raise ValueError(f"pinned immutable SHA-256 mismatch for {rel_path}")

    return manifest_map


def verify_release_integrity(
    repo_root: Path,
    *,
    bytes_cache: dict[Path, bytes] | None = None,
) -> dict[str, object]:
    """Run complete release integrity verification using a shared single-read bytes_cache."""
    root = resolve_safe_path(repo_root, expect_dir=True, must_exist=True)
    cache = bytes_cache if bytes_cache is not None else {}

    scan_repository_inventory(root)
    validate_git_dir(root)
    manifest_map = validate_sha256sums_and_immutable(root, bytes_cache=cache)

    _, zenodo_raw = read_regular_file_bytes(root / ".zenodo.json", bytes_cache=cache)
    validate_zenodo_json_bytes(zenodo_raw)

    _, png_raw = read_regular_file_bytes(root / CANONICAL_FIGURE_REL, bytes_cache=cache)
    png_info = validate_png_bytes(png_raw, require_pillow=True)

    return {
        "tracked_files": len(manifest_map),
        "immutable_files": len(IMMUTABLE_RELEASE_SHA256),
        "figure_info": png_info,
    }


def collect_protected_inodes(repo_root: Path) -> tuple[set[tuple[int, int]], set[tuple[int, int]]]:
    """Collect (st_dev, st_ino) sets for all repository directories and files including .git."""
    root = resolve_safe_path(repo_root, expect_dir=True, must_exist=True)
    dir_inodes: set[tuple[int, int]] = set()
    file_inodes: set[tuple[int, int]] = set()
    st_root = os.lstat(root)
    dir_inodes.add((st_root.st_dev, st_root.st_ino))

    for dirpath, dirnames, filenames in os.walk(
        root, topdown=True, followlinks=False, onerror=_raise_walk_error
    ):
        base = Path(dirpath)
        for dname in dirnames:
            st_d = os.lstat(base / dname)
            if not stat.S_ISLNK(st_d.st_mode):
                dir_inodes.add((st_d.st_dev, st_d.st_ino))
        for fname in filenames:
            st_f = os.lstat(base / fname)
            if not stat.S_ISLNK(st_f.st_mode):
                file_inodes.add((st_f.st_dev, st_f.st_ino))
    return dir_inodes, file_inodes


def _norm_containment_str(path: Path) -> str:
    s = unicodedata.normalize("NFC", str(path))
    if sys.platform == "darwin":
        return s.casefold()
    return s


def _path_is_contained(candidate: Path, container: Path) -> bool:
    c_str = _norm_containment_str(candidate)
    r_str = _norm_containment_str(container)
    if c_str == r_str:
        return True
    prefix = r_str if r_str.endswith("/") else r_str + "/"
    return c_str.startswith(prefix)


class BoundOutputTarget:
    """Pre-preflight bound output target holding an open O_DIRECTORY ancestor fd."""

    def __init__(
        self,
        *,
        ancestor_fd: int,
        ancestor_path: Path,
        ancestor_id: tuple[int, int],
        missing_subdirs: list[str],
        filename: str,
        resolved_path: Path,
        is_canonical: bool,
        protected_file_inodes: set[tuple[int, int]],
    ) -> None:
        self.ancestor_fd = ancestor_fd
        self.ancestor_path = ancestor_path
        self.ancestor_id = ancestor_id
        self.missing_subdirs = missing_subdirs
        self.filename = filename
        self.resolved_path = resolved_path
        self.is_canonical = is_canonical
        self.protected_file_inodes = protected_file_inodes
        self._closed = False

    def close(self) -> None:
        if not self._closed:
            os.close(self.ancestor_fd)
            self._closed = True

    def __enter__(self) -> "BoundOutputTarget":
        return self

    def __exit__(self, exc_type: object, exc_val: object, exc_tb: object) -> None:
        self.close()


def prepare_output_target(
    raw_output_path: object,
    *,
    repo_root: Path,
    canonical_dir_rel: str,
    canonical_filename: str,
    allow_create_dirs: bool = False,
) -> BoundOutputTarget:
    """Resolve and bind an output file target with dir_fd, .git blocking, and repo containment."""
    require_bool(allow_create_dirs, "allow_create_dirs")
    require_str(canonical_dir_rel, "canonical_dir_rel", non_empty=True)
    require_str(canonical_filename, "canonical_filename", non_empty=True)

    root = resolve_safe_path(repo_root, expect_dir=True, must_exist=True)
    resolved = resolve_safe_path(
        raw_output_path,
        expect_regular=False,
        expect_dir=False,
        must_exist=False,
        allow_os_leading_symlinks=True,
        forbid_trailing_slash=True,
        forbid_git_components=True,
    )

    filename = resolved.name
    require_str(filename, "output filename", non_empty=True, max_len=255)
    if filename in (".", "..") or "/" in filename:
        raise ValueError("invalid output filename")
    if is_git_component(filename):
        raise ValueError("output filename must not be .git")

    parent_dir = resolved.parent
    protected_dirs, protected_files = collect_protected_inodes(root)
    canonical_dir = resolve_safe_path(root / canonical_dir_rel, expect_dir=True, must_exist=True)
    canonical_dir_st = os.lstat(canonical_dir)
    canonical_dir_id = (canonical_dir_st.st_dev, canonical_dir_st.st_ino)
    root_st = os.lstat(root)
    root_id = (root_st.st_dev, root_st.st_ino)

    # Walk up to deepest existing ancestor directory.
    missing_rev: list[str] = []
    cur = parent_dir
    while True:
        if is_git_component(cur.name):
            raise ValueError("output ancestor must not be .git")
        try:
            st_cur = os.lstat(cur)
            if stat.S_ISLNK(st_cur.st_mode) or not stat.S_ISDIR(st_cur.st_mode):
                raise ValueError(f"output ancestor is not a real directory: {cur}")
            break
        except FileNotFoundError:
            if not allow_create_dirs:
                raise ValueError(f"output parent directory does not exist: {parent_dir}") from None
            if cur == cur.parent:
                raise ValueError("unable to locate existing output ancestor") from None
            missing_rev.append(cur.name)
            cur = cur.parent

    missing_subdirs = list(reversed(missing_rev))
    for sub in missing_subdirs:
        if is_git_component(sub):
            raise ValueError("cannot create .git directory")

    # Bind existing ancestor directory immediately via O_DIRECTORY | O_NOFOLLOW.
    dir_flags = os.O_RDONLY | os.O_DIRECTORY | getattr(os, "O_NOFOLLOW", 0)
    dir_flags |= getattr(os, "O_CLOEXEC", 0)
    ancestor_fd = os.open(cur, dir_flags)
    try:
        st_lstat = os.lstat(cur)
        st_fstat = os.fstat(ancestor_fd)
        if not stat.S_ISDIR(st_fstat.st_mode):
            raise ValueError("bound ancestor is not a directory")
        ancestor_id = (st_fstat.st_dev, st_fstat.st_ino)
        if ancestor_id != (st_lstat.st_dev, st_lstat.st_ino):
            raise ValueError("ancestor directory changed during binding")

        # Check all existing ancestors for .git names and repo containment.
        in_repo = _path_is_contained(resolved, root) or _path_is_contained(parent_dir, root)
        walk_p = cur
        while True:
            if walk_p.name and is_git_component(walk_p.name):
                raise ValueError("refusing to write inside a .git directory")
            w_st = os.lstat(walk_p)
            w_id = (w_st.st_dev, w_st.st_ino)
            if w_id == root_id or w_id in protected_dirs:
                in_repo = True
            if walk_p == walk_p.parent:
                break
            walk_p = walk_p.parent

        # Check if an existing target file hits a protected inode or existing .git entry.
        is_canonical = False
        final_name = filename
        if not missing_subdirs:
            if ancestor_id == canonical_dir_id and (
                unicodedata.normalize("NFC", filename).casefold()
                == canonical_filename.casefold()
            ):
                is_canonical = True
                final_name = canonical_filename

            try:
                st_existing = os.lstat(final_name, dir_fd=ancestor_fd)
            except FileNotFoundError:
                st_existing = None
            if st_existing is not None:
                if stat.S_ISLNK(st_existing.st_mode) or not stat.S_ISREG(st_existing.st_mode):
                    raise ValueError("refusing to overwrite symlink or non-regular file")
                existing_id = (st_existing.st_dev, st_existing.st_ino)
                if existing_id in protected_files and not is_canonical:
                    raise ValueError("refusing to overwrite protected repository file")

        if in_repo and not is_canonical:
            raise ValueError(
                "refusing to write non-canonical path inside repository; "
                "use --output-dir or -o outside the repository"
            )

        return BoundOutputTarget(
            ancestor_fd=ancestor_fd,
            ancestor_path=cur,
            ancestor_id=ancestor_id,
            missing_subdirs=missing_subdirs,
            filename=final_name,
            resolved_path=parent_dir / final_name,
            is_canonical=is_canonical,
            protected_file_inodes=protected_files,
        )
    except Exception:
        os.close(ancestor_fd)
        raise


def publish_bytes_atomically(
    target: BoundOutputTarget,
    payload: bytes,
    *,
    canonical_expected_sha256: str | None = None,
) -> Path:
    """Publish bytes atomically relative to a bound dir_fd using O_EXCL and os.replace."""
    if not isinstance(target, BoundOutputTarget):
        raise ValueError("target must be a BoundOutputTarget")
    if type(payload) is not bytes:
        raise ValueError("payload must be bytes")
    if target.is_canonical:
        if canonical_expected_sha256 is None:
            raise ValueError("canonical target requires pinned expected SHA-256")
        actual_hex = hashlib.sha256(payload).hexdigest()
        if actual_hex != canonical_expected_sha256:
            raise ValueError(
                "rendered output differs from pinned immutable canonical artifact; "
                "refusing to overwrite shipped file. Use --output-dir or -o outside the repository."
            )

    st_now = os.fstat(target.ancestor_fd)
    if (st_now.st_dev, st_now.st_ino) != target.ancestor_id:
        raise ValueError("bound ancestor descriptor identity changed")

    dir_flags = os.O_RDONLY | os.O_DIRECTORY | getattr(os, "O_NOFOLLOW", 0)
    dir_flags |= getattr(os, "O_CLOEXEC", 0)
    cur_fd = os.dup(target.ancestor_fd)
    try:
        for sub in target.missing_subdirs:
            if is_git_component(sub):
                raise ValueError("refusing to create .git directory")
            try:
                os.mkdir(sub, 0o755, dir_fd=cur_fd)
            except FileExistsError:
                pass
            next_fd = os.open(sub, dir_flags, dir_fd=cur_fd)
            os.close(cur_fd)
            cur_fd = next_fd

        try:
            st_existing = os.lstat(target.filename, dir_fd=cur_fd)
        except FileNotFoundError:
            st_existing = None
        if st_existing is not None:
            if stat.S_ISLNK(st_existing.st_mode) or not stat.S_ISREG(st_existing.st_mode):
                raise ValueError("refusing to replace symlink or non-regular file")
            existing_id = (st_existing.st_dev, st_existing.st_ino)
            if existing_id in target.protected_file_inodes and not target.is_canonical:
                raise ValueError("refusing to overwrite protected repository file")

        tmp_name = f".tmp_{os.getpid()}_{secrets.token_hex(8)}"
        open_flags = (
            os.O_WRONLY
            | os.O_CREAT
            | os.O_EXCL
            | getattr(os, "O_NOFOLLOW", 0)
            | getattr(os, "O_CLOEXEC", 0)
        )
        tmp_fd = os.open(tmp_name, open_flags, 0o644, dir_fd=cur_fd)
        try:
            view = memoryview(payload)
            written = 0
            while written < len(payload):
                n = os.write(tmp_fd, view[written:])
                if n <= 0:
                    raise ValueError("short write during atomic publish")
                written += n
            os.fsync(tmp_fd)
        except Exception:
            os.close(tmp_fd)
            try:
                os.unlink(tmp_name, dir_fd=cur_fd)
            except OSError:
                pass
            raise
        os.close(tmp_fd)

        try:
            os.replace(tmp_name, target.filename, src_dir_fd=cur_fd, dst_dir_fd=cur_fd)
        except Exception:
            try:
                os.unlink(tmp_name, dir_fd=cur_fd)
            except OSError:
                pass
            raise
    finally:
        os.close(cur_fd)

    return target.resolved_path


def run_guard_selftest() -> None:
    """Run in-memory self-tests for core guard primitives."""
    require_int(5, "x", lo=1, hi=10)
    for bad in (True, False, "5", 5.0):
        try:
            require_int(bad, "x")
        except ValueError:
            pass
        else:
            raise ValueError("require_int accepted non-int")
    try:
        require_int(5, "x", lo=True)  # type: ignore[arg-type]
    except ValueError:
        pass
    else:
        raise ValueError("require_int accepted bool bound")

    require(parse_strict_int_token("0") == 0, "zero failed")
    require(parse_strict_int_token("42", lo=1, hi=100) == 42, "42 failed")
    for bad_tok in ("01", "+1", "-0", "42\n", " 42", "42 ", "1e2", ""):
        try:
            parse_strict_int_token(bad_tok)
        except ValueError:
            pass
        else:
            raise ValueError(f"accepted malformed token {bad_tok!r}")

    for bad_json in (
        '{"a": NaN}',
        '{"a": Infinity}',
        '{"a": -Infinity}',
        '{"a": -0}',
        '{"a": -0.0}',
        '{"a": 1e500}',
        '{"a": 1e-500}',
        '{"a": 1, "a": 2}',
    ):
        try:
            loads_strict_json(bad_json)
        except ValueError:
            pass
        else:
            raise ValueError(f"strict JSON accepted {bad_json}")

    validate_orcid("0009-0002-3379-4540")
    try:
        validate_orcid("0009-0002-3379-4541")
    except ValueError:
        pass
    else:
        raise ValueError("bad ORCID checksum accepted")

    validate_git_ref_name("refs/heads/main")
    for bad_ref in ("refs/heads/invalid.", "refs/heads/a.lock", "refs/heads/a..b", "heads/main"):
        try:
            validate_git_ref_name(bad_ref)
        except ValueError:
            pass
        else:
            raise ValueError(f"bad git ref accepted: {bad_ref}")

    for bad_text in (b"\xef\xbb\xbfabc\n", b"a\x00b\n", b"a\r\nb\r\n", "a\u2028b\n".encode("utf-8")):
        try:
            decode_strict_utf8(bad_text, allow_crlf=False)
        except ValueError:
            pass
        else:
            raise ValueError("bad text accepted by decode_strict_utf8")
