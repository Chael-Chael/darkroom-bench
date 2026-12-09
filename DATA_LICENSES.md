# Data licenses

Every image file in this repository is listed here. A file that is not listed must not be committed.

## Task data

| File | Source | Author | License | SHA-256 |
|---|---|---|---|---|
| tasks/look-transfer/environment/data/a.dng | [raw.pixls.us #1626, Pentax K-S2](https://raw.pixls.us/getfile.php/1626/nice/Pentax%20-%20K-S2%20-%2012bit%20%283%3A2%29.DNG) | Uncredited contributor | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | `d23916a31f09c961e6050e4120bbcd92f7847080f9e40fad8dc7047ead1dec2d` |
| tasks/look-transfer/environment/data/b.dng | [raw.pixls.us #1731, Pentax MX-1](https://raw.pixls.us/getfile.php/1731/nice/Pentax%20-%20MX-1%20-%2012bit%20%284%3A3%29.dng) | Uncredited contributor | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | `b00f3fd42479bbaba7a00b2b6fa3e5f5d213c51d591adff4f6eb4a768ecd1ce9` |
| tasks/look-transfer/environment/data/a_graded.jpg | Rendered from a.dng with darktable 5.6.2 and the hidden look at width 1024 (Pillow JPEG quality 98, 4:4:4) | Same as a.dng | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | `304eb972f14922990846150c5bae6c820c794cadc11567520f7db54a1fd947d0` |

`tasks/look-transfer/tests/data/{a.dng,b.dng,a_graded.jpg}` are verifier copies synced from `environment/data/` by `scripts/sync.py` under the same CC0 1.0 license.

Preferred sources: [raw.pixls.us](https://raw.pixls.us/) (CC0) and Creative Commons RAWs from the [discuss.pixls.us PlayRaw](https://discuss.pixls.us/c/software/playraw/) threads. Keep each file under 30 MB.

## Not in this repository

- Photographer reference images in `experimental/` are copyrighted. `experimental/styles.json` stores only titles and source links.
- Pilot RAWs from PlayRaw threads are larger than 30 MB or need attribution checks. They are kept outside git.
