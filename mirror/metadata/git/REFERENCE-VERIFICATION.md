# 引用与包分发核验

- 分支/标签引用总数：21（不含本地 remote-tracking 引用）
- 远端分支/标签全部一致：True
- Composer/Packagist 版本：19（其中 18 个有 dist 包）

| 版本 | Packagist reference | 当前 Git tag SHA | 一致 |
|---|---|---|---|
| v2.0.5 | `2ada93fb45efb0a2c9e45084687bcc2fa3af89ca` | `2ada93fb45efb0a2c9e45084687bcc2fa3af89ca` | True |
| v2.0.3 | `b186b290dff0f20e85ef9ca66fa1810e3a19e36f` | `01f4d384789b849c255ac7c9988e8a9533c4a984` | False |
| v2.0.2 | `ac61a5ad11e35457f83543527d5a2fc04fc095ec` | `a2e9ac3817b650044a32d520b00e2587c88fa887` | False |
| v2.0.1 | `ee21c71bcc209c779ede20f396034185569db38e` | `287b60291133f40b5415d172566b08ca25f0faed` | False |
| v1.0.2 | `024c0bd67d84a82c7c2ebe5f390e8d8b16284ef9` | `cfdba5da3c0f13828f4d3737429761977cafe08d` | False |
| v1.0.1 | `06c99bd074bb23e439097716b5b58e8090bc5d11` | `a7200f85450185c21b2db092bc619c8fc1e2e960` | False |
| v1.0.0 | `c2d56389a5594dc895b7df413fec124608970387` | `729eae99d3b4ecc831b7f91f1f9e7b66a783aa9f` | False |
| v0.0.12 | `a7e8b98df0f3fe1bec31d36cdcc7b594123b9a27` | `41902f3169d9c5fa3a7f58a5d0a8bdb1fb7499cc` | False |
| v0.0.11 | `无 dist` | `c5e1fb082b3b308016ee667429f8d8de03fc0bb4` | None |
| v0.0.10 | `8dc65d1c7dc3c25f69991c67e0c3330fa8687018` | `5b27747a4f3e714cf34369464d3d9319bd8a1d8c` | False |
| v0.0.9 | `2c22a98ece860f16b14ee79a5476004fda15f993` | `60c56634b9eaf5fb77944da5d0da7616caf53003` | False |
| v0.0.8 | `4c58dc74c9f21a420cc6ddcb21ca58c34c8e071f` | `87ba859f3c0a8e72d3e1a4931a7d795b1fb6360a` | False |
| v0.0.7 | `c60915ebe73379e551941bba58e3bcdceb3acd4b` | `7f448acf85c0e22623f12139834aae32cd2541ae` | False |
| v0.0.6 | `0bd6e95d928f8b55446fdbc8bb76f103e2256b73` | `42d5ae63cee4dcc60879a9f3d3cdda831162b0cb` | False |
| v0.0.5 | `b9d253c07212ae98ab386cba3444c82fe0026b6f` | `a48066ec5f02b93ee288b9f88dd2d379028d8cb3` | False |
| v0.0.4 | `703b916acb0723ecad84a3e583ffc2ced41992b8` | `2938462560e6d85673cbeec1c2d6e86bb145fd66` | False |
| v0.0.3 | `75da10e32088a7d92df117c24bf1bb8ae33c9e3b` | `e5d4a9038d06e8ac666a784968ff8db0399a17bb` | False |
| v0.0.2 | `08c716c99e782cfefd1e0df035a137de82a392b0` | `c529e6114d9ebdb1adbab882556ab6133f86f4c5` | False |
| v0.0.1 | `189db82c735574caf1ee9c1ca806e51e71cc78fa` | `13241db3ce72ee23bb5a5281324f5b9650f7e90c` | False |

## 说明

- v0.0.11 has Packagist version metadata but no dist URL; all Git tags and GitHub Codeload/Packagist sources that are available are preserved.
- v2.0.3 Packagist dist reference is b186b290dff0f20e85ef9ca66fa1810e3a19e36f, while the current Git tag v2.0.3 points to 01f4d384789b849c255ac7c9988e8a9533c4a984. Both the current Git tag archive and historical Packagist ZIP are preserved; this records a tag-move/version-metadata discrepancy.
