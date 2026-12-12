# Experiment 107: Do more paired starting measurements help XRD-assisted Bayesian optimization?

- Experiment number: **107**
- Experiment key: `study:p5-six-ten-fifteen-paired-starts`
- Status: `science_complete`
- [Original report](../studies/p5-six-ten-fifteen-paired-starts/FINDINGS.md)
- Original report SHA-256: `80910f5d8f2447ffe69db5c365bf09daec9233f528bb713da40dad48222e8fbe`

Experiment 107 compared 6, 10 and 15 paired starts within the same 20-property horizon across 96 synthetic worlds. Relative to six starts, larger starts supported lower absolute XRD-assisted final regret in 0 of 16 comparisons. The XRD advantage increased against both controls in 0 comparisons, and both conditions held in 0. XRD met the 0.05 target-SD practical margin against both controls in 0 of 24 geometry, start-size and descriptor combinations.

![Mean final regret for each initial sample size and synthesis geometry](../studies/p5-six-ten-fifteen-paired-starts/e107_results.png)

All optimization results use confirmed simple regret after 20 paid observations, including the starting set. Units are generating-target standard deviations. Brackets contain pointwise 95% intervals from common whole-world paired resamples. Practical support requires both lower bounds against synthesis-only and independent spectra to exceed 0.05. An upper bound below 0.05 for either comparison excludes the joint practical result.

Fifteen starts raised mean XRD-assisted regret relative to six in 8 of eight combinations, with 4 paired intervals entirely favoring six. At ten starts, 2 intervals entirely favored six. Of the 24 practical XRD comparisons, 10 were excluded and 14 remained unresolved.

The fixed descriptor with ten covered starts in the six-active setting gained +0.1163 [+0.0349, +0.1981] over synthesis-only and +0.1053 [+0.0372, +0.1727] over independent spectra. Both lower bounds were below the practical margin. In the same setting, moving from six to ten starts improved absolute XRD-assisted regret by +0.0334 [-0.0335, +0.0995], with an interval spanning zero. The change in synthesis-only regret expressed on the same improvement scale was -0.0759 [-0.1483, -0.0049].

## XRD gains within a start size

| Synthesis geometry and coverage | Starts | Descriptor | Over synthesis only | Over independent spectra | Over locally shuffled informative spectra | Practical result |
|---|---:|---|---:|---:|---:|---:|---|
| Two active inputs | 6 | Fixed phase descriptor | +0.0152 [-0.0069, +0.0408] | +0.0111 [-0.0094, +0.0340] | +0.0059 [-0.0074, +0.0213] | Excluded |
| Two active inputs | 6 | Start-trained PCA | +0.0148 [-0.0069, +0.0401] | +0.0121 [-0.0064, +0.0344] | +0.0226 [-0.0022, +0.0518] | Excluded |
| Two active inputs | 10 | Fixed phase descriptor | -0.0184 [-0.0505, +0.0082] | -0.0266 [-0.0581, -0.0014] | +0.0006 [-0.0191, +0.0195] | Excluded |
| Two active inputs | 10 | Start-trained PCA | -0.0046 [-0.0253, +0.0133] | +0.0020 [-0.0076, +0.0126] | -0.0045 [-0.0212, +0.0078] | Excluded |
| Two active inputs | 15 | Fixed phase descriptor | +0.0028 [-0.0324, +0.0407] | +0.0060 [-0.0232, +0.0394] | +0.0041 [-0.0191, +0.0298] | Excluded |
| Two active inputs | 15 | Start-trained PCA | -0.0121 [-0.0439, +0.0162] | -0.0135 [-0.0386, +0.0053] | -0.0144 [-0.0426, +0.0085] | Excluded |
| Two active and four inert inputs | 6 | Fixed phase descriptor | +0.0077 [-0.0358, +0.0483] | +0.0113 [-0.0439, +0.0644] | +0.0016 [-0.0477, +0.0499] | Excluded |
| Two active and four inert inputs | 6 | Start-trained PCA | -0.0204 [-0.0801, +0.0337] | +0.0394 [-0.0181, +0.0973] | +0.0037 [-0.0607, +0.0616] | Excluded |
| Two active and four inert inputs | 10 | Fixed phase descriptor | +0.0036 [-0.0529, +0.0564] | -0.0030 [-0.0606, +0.0508] | -0.0106 [-0.0577, +0.0303] | Unresolved |
| Two active and four inert inputs | 10 | Start-trained PCA | -0.0133 [-0.0466, +0.0199] | -0.0221 [-0.0721, +0.0250] | -0.0307 [-0.0695, +0.0075] | Excluded |
| Two active and four inert inputs | 15 | Fixed phase descriptor | +0.0160 [-0.0429, +0.0715] | -0.0092 [-0.0748, +0.0523] | -0.0091 [-0.0562, +0.0339] | Unresolved |
| Two active and four inert inputs | 15 | Start-trained PCA | -0.0146 [-0.0624, +0.0287] | +0.0062 [-0.0318, +0.0480] | -0.0518 [-0.1034, -0.0070] | Excluded |
| Six active inputs, covered starts | 6 | Fixed phase descriptor | +0.0070 [-0.0718, +0.0859] | +0.0362 [-0.0393, +0.1119] | -0.0255 [-0.1044, +0.0551] | Unresolved |
| Six active inputs, covered starts | 6 | Start-trained PCA | +0.0029 [-0.0731, +0.0770] | +0.0335 [-0.0426, +0.1087] | -0.0237 [-0.0963, +0.0482] | Unresolved |
| Six active inputs, covered starts | 10 | Fixed phase descriptor | +0.1163 [+0.0349, +0.1981] | +0.1053 [+0.0372, +0.1727] | +0.1185 [+0.0408, +0.1941] | Unresolved |
| Six active inputs, covered starts | 10 | Start-trained PCA | +0.0406 [-0.0264, +0.1117] | +0.0213 [-0.0319, +0.0740] | +0.0217 [-0.0527, +0.0949] | Unresolved |
| Six active inputs, covered starts | 15 | Fixed phase descriptor | +0.0262 [-0.0451, +0.0957] | +0.0256 [-0.0378, +0.0900] | +0.0067 [-0.0696, +0.0815] | Unresolved |
| Six active inputs, covered starts | 15 | Start-trained PCA | +0.0135 [-0.0360, +0.0643] | +0.0266 [-0.0312, +0.0855] | +0.0044 [-0.0474, +0.0574] | Unresolved |
| Six active inputs, confined starts | 6 | Fixed phase descriptor | +0.0691 [-0.0001, +0.1393] | +0.0480 [-0.0385, +0.1345] | +0.0646 [-0.0137, +0.1444] | Unresolved |
| Six active inputs, confined starts | 6 | Start-trained PCA | +0.1218 [+0.0383, +0.2082] | +0.1016 [+0.0220, +0.1865] | +0.1199 [+0.0315, +0.2093] | Unresolved |
| Six active inputs, confined starts | 10 | Fixed phase descriptor | +0.0575 [-0.0161, +0.1340] | +0.0927 [+0.0164, +0.1728] | +0.0674 [-0.0075, +0.1438] | Unresolved |
| Six active inputs, confined starts | 10 | Start-trained PCA | +0.0439 [-0.0276, +0.1139] | +0.0926 [+0.0233, +0.1650] | +0.0596 [-0.0052, +0.1230] | Unresolved |
| Six active inputs, confined starts | 15 | Fixed phase descriptor | +0.0191 [-0.0439, +0.0834] | +0.0210 [-0.0387, +0.0804] | -0.0215 [-0.0868, +0.0429] | Unresolved |
| Six active inputs, confined starts | 15 | Start-trained PCA | +0.0479 [-0.0174, +0.1181] | +0.0377 [-0.0195, +0.1002] | -0.0072 [-0.0667, +0.0510] | Unresolved |

## Changing the initial sample size

Positive absolute changes indicate lower final regret at the larger start size. Positive changes in the other columns indicate a larger advantage over the corresponding control. An interval with a strictly positive lower bound supports the corresponding directional change.

| Synthesis geometry and coverage | Starts | Descriptor | Absolute synthesis-only regret improvement | Absolute XRD regret improvement | Change in gain over synthesis only | Change in gain over independent spectra | Change in gain over local shuffle |
|---|---|---|---:|---:|---:|---:|---:|
| Two active inputs | 10 vs 6 | Fixed phase descriptor | -0.0114 [-0.0304, +0.0094] | -0.0450 [-0.0814, -0.0149] | -0.0336 [-0.0715, -0.0001] | -0.0377 [-0.0756, -0.0048] | -0.0053 [-0.0274, +0.0158] |
| Two active inputs | 10 vs 6 | Start-trained PCA | -0.0114 [-0.0304, +0.0094] | -0.0308 [-0.0546, -0.0108] | -0.0194 [-0.0489, +0.0065] | -0.0101 [-0.0345, +0.0118] | -0.0271 [-0.0638, +0.0020] |
| Two active inputs | 15 vs 10 | Fixed phase descriptor | -0.0646 [-0.1036, -0.0304] | -0.0434 [-0.0769, -0.0116] | +0.0212 [-0.0156, +0.0640] | +0.0326 [-0.0056, +0.0764] | +0.0035 [-0.0273, +0.0355] |
| Two active inputs | 15 vs 10 | Start-trained PCA | -0.0646 [-0.1036, -0.0304] | -0.0720 [-0.1122, -0.0365] | -0.0074 [-0.0418, +0.0246] | -0.0156 [-0.0426, +0.0064] | -0.0099 [-0.0427, +0.0191] |
| Two active inputs | 15 vs 6 | Fixed phase descriptor | -0.0760 [-0.1196, -0.0351] | -0.0884 [-0.1301, -0.0506] | -0.0124 [-0.0527, +0.0287] | -0.0051 [-0.0452, +0.0347] | -0.0018 [-0.0299, +0.0276] |
| Two active inputs | 15 vs 6 | Start-trained PCA | -0.0760 [-0.1196, -0.0351] | -0.1028 [-0.1498, -0.0598] | -0.0268 [-0.0650, +0.0083] | -0.0256 [-0.0577, +0.0014] | -0.0369 [-0.0771, -0.0014] |
| Two active and four inert inputs | 10 vs 6 | Fixed phase descriptor | -0.0144 [-0.0596, +0.0300] | -0.0185 [-0.0698, +0.0292] | -0.0041 [-0.0621, +0.0522] | -0.0143 [-0.0779, +0.0446] | -0.0122 [-0.0848, +0.0565] |
| Two active and four inert inputs | 10 vs 6 | Start-trained PCA | -0.0144 [-0.0596, +0.0300] | -0.0072 [-0.0768, +0.0660] | +0.0071 [-0.0577, +0.0761] | -0.0615 [-0.1358, +0.0099] | -0.0344 [-0.1006, +0.0371] |
| Two active and four inert inputs | 15 vs 10 | Fixed phase descriptor | -0.0416 [-0.0935, +0.0074] | -0.0291 [-0.0811, +0.0192] | +0.0125 [-0.0492, +0.0741] | -0.0062 [-0.0661, +0.0510] | +0.0015 [-0.0541, +0.0554] |
| Two active and four inert inputs | 15 vs 10 | Start-trained PCA | -0.0416 [-0.0935, +0.0074] | -0.0429 [-0.1044, +0.0156] | -0.0013 [-0.0574, +0.0523] | +0.0283 [-0.0307, +0.0898] | -0.0211 [-0.0752, +0.0264] |
| Two active and four inert inputs | 15 vs 6 | Fixed phase descriptor | -0.0559 [-0.1110, -0.0047] | -0.0475 [-0.1031, +0.0010] | +0.0084 [-0.0554, +0.0673] | -0.0205 [-0.0975, +0.0524] | -0.0107 [-0.0742, +0.0480] |
| Two active and four inert inputs | 15 vs 6 | Start-trained PCA | -0.0559 [-0.1110, -0.0047] | -0.0501 [-0.1109, +0.0140] | +0.0058 [-0.0661, +0.0844] | -0.0332 [-0.1050, +0.0405] | -0.0555 [-0.1311, +0.0238] |
| Six active inputs, covered starts | 10 vs 6 | Fixed phase descriptor | -0.0759 [-0.1483, -0.0049] | +0.0334 [-0.0335, +0.0995] | +0.1093 [+0.0217, +0.2016] | +0.0691 [-0.0179, +0.1581] | +0.1440 [+0.0449, +0.2425] |
| Six active inputs, covered starts | 10 vs 6 | Start-trained PCA | -0.0759 [-0.1483, -0.0049] | -0.0382 [-0.1222, +0.0478] | +0.0377 [-0.0562, +0.1398] | -0.0122 [-0.0961, +0.0733] | +0.0454 [-0.0456, +0.1354] |
| Six active inputs, covered starts | 15 vs 10 | Fixed phase descriptor | -0.0054 [-0.0739, +0.0644] | -0.0955 [-0.1524, -0.0416] | -0.0901 [-0.1648, -0.0178] | -0.0796 [-0.1534, -0.0058] | -0.1118 [-0.1935, -0.0325] |
| Six active inputs, covered starts | 15 vs 10 | Start-trained PCA | -0.0054 [-0.0739, +0.0644] | -0.0324 [-0.1039, +0.0400] | -0.0271 [-0.0950, +0.0377] | +0.0053 [-0.0607, +0.0715] | -0.0173 [-0.0926, +0.0614] |
| Six active inputs, covered starts | 15 vs 6 | Fixed phase descriptor | -0.0812 [-0.1591, -0.0024] | -0.0620 [-0.1353, +0.0112] | +0.0192 [-0.0686, +0.1073] | -0.0106 [-0.0935, +0.0737] | +0.0322 [-0.0653, +0.1287] |
| Six active inputs, covered starts | 15 vs 6 | Start-trained PCA | -0.0812 [-0.1591, -0.0024] | -0.0706 [-0.1521, +0.0116] | +0.0106 [-0.0705, +0.0927] | -0.0069 [-0.0992, +0.0829] | +0.0280 [-0.0515, +0.1078] |
| Six active inputs, confined starts | 10 vs 6 | Fixed phase descriptor | +0.0361 [-0.0282, +0.1039] | +0.0245 [-0.0234, +0.0753] | -0.0116 [-0.0929, +0.0642] | +0.0447 [-0.0534, +0.1434] | +0.0028 [-0.1047, +0.1075] |
| Six active inputs, confined starts | 10 vs 6 | Start-trained PCA | +0.0361 [-0.0282, +0.1039] | -0.0418 [-0.1065, +0.0201] | -0.0779 [-0.1761, +0.0130] | -0.0090 [-0.0956, +0.0773] | -0.0603 [-0.1636, +0.0345] |
| Six active inputs, confined starts | 15 vs 10 | Fixed phase descriptor | -0.0808 [-0.1600, -0.0084] | -0.1192 [-0.1939, -0.0476] | -0.0384 [-0.1220, +0.0464] | -0.0718 [-0.1554, +0.0119] | -0.0889 [-0.1805, +0.0023] |
| Six active inputs, confined starts | 15 vs 10 | Start-trained PCA | -0.0808 [-0.1600, -0.0084] | -0.0768 [-0.1563, +0.0003] | +0.0041 [-0.0740, +0.0901] | -0.0549 [-0.1324, +0.0279] | -0.0668 [-0.1448, +0.0110] |
| Six active inputs, confined starts | 15 vs 6 | Fixed phase descriptor | -0.0447 [-0.1363, +0.0461] | -0.0947 [-0.1735, -0.0193] | -0.0500 [-0.1304, +0.0305] | -0.0270 [-0.1207, +0.0683] | -0.0861 [-0.1927, +0.0131] |
| Six active inputs, confined starts | 15 vs 6 | Start-trained PCA | -0.0447 [-0.1363, +0.0461] | -0.1186 [-0.1955, -0.0416] | -0.0738 [-0.1730, +0.0245] | -0.0639 [-0.1571, +0.0275] | -0.1271 [-0.2392, -0.0211] |

## Coverage and representation

With six starts and the fixed descriptor, the covered-minus-confined changes were -0.0621 [-0.1556, +0.0294] for the gain over synthesis-only and -0.0118 [-0.1022, +0.0812] for the gain over matched independent spectra. The registered joint coverage criterion was unmet.

In the covered six-active worlds, the change toward a smaller fixed-descriptor advantage over PCA was +0.0037 [-0.0876, +0.0964] for matched-source final gain and -0.0086 [-0.0817, +0.0649] for gain over synthesis-only. A positive value indicates narrowing from 6 to 15 starts. The registered matched-source criterion was unmet. This comparison includes the shorter adaptive suffix at 15 starts.

The three main geometries share starting recipe IDs. Adding inert coordinates leaves the generated property and spectra fixed. Making six coordinates active changes the generating covariance. The confined schedule changes the initial locations within the same six-active world. The fixed descriptor encodes prior knowledge of the simulated peaks. PCA learns its representation only from the paid start scans. The latent benchmark uses privileged covariance and structural values at its own paid recipes.

| Geometry change | Starts | Descriptor | Change in gain over synthesis only | Change in gain over independent spectra |
|---|---:|---|---:|---:|
| Add four inert inputs | 6 | Fixed phase descriptor | -0.0075 [-0.0547, +0.0369] | +0.0002 [-0.0538, +0.0526] |
| Add four inert inputs | 6 | Start-trained PCA | -0.0352 [-0.0988, +0.0229] | +0.0273 [-0.0337, +0.0895] |
| Add four inert inputs | 10 | Fixed phase descriptor | +0.0220 [-0.0415, +0.0850] | +0.0236 [-0.0436, +0.0897] |
| Add four inert inputs | 10 | Start-trained PCA | -0.0087 [-0.0467, +0.0300] | -0.0242 [-0.0752, +0.0243] |
| Add four inert inputs | 15 | Fixed phase descriptor | +0.0133 [-0.0575, +0.0821] | -0.0152 [-0.0948, +0.0562] |
| Add four inert inputs | 15 | Start-trained PCA | -0.0026 [-0.0563, +0.0484] | +0.0197 [-0.0157, +0.0592] |
| Six active vs two active | 6 | Fixed phase descriptor | -0.0082 [-0.0911, +0.0750] | +0.0251 [-0.0524, +0.1029] |
| Six active vs two active | 6 | Start-trained PCA | -0.0119 [-0.0913, +0.0655] | +0.0214 [-0.0550, +0.0966] |
| Six active vs two active | 10 | Fixed phase descriptor | +0.1347 [+0.0486, +0.2219] | +0.1318 [+0.0563, +0.2090] |
| Six active vs two active | 10 | Start-trained PCA | +0.0452 [-0.0245, +0.1180] | +0.0193 [-0.0343, +0.0733] |
| Six active vs two active | 15 | Fixed phase descriptor | +0.0234 [-0.0573, +0.1015] | +0.0196 [-0.0509, +0.0892] |
| Six active vs two active | 15 | Start-trained PCA | +0.0256 [-0.0285, +0.0809] | +0.0402 [-0.0152, +0.0972] |

## All absolute policy means

| Synthesis geometry and coverage | Starts | Synthesis only | Fixed informative | Fixed independent | Fixed shuffled | PCA informative | PCA independent | PCA shuffled | Latent benchmark |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Two active inputs | 6 | 0.0471 | 0.0319 | 0.0431 | 0.0378 | 0.0324 | 0.0444 | 0.0549 | — |
| Two active inputs | 10 | 0.0585 | 0.0769 | 0.0504 | 0.0775 | 0.0631 | 0.0652 | 0.0586 | — |
| Two active inputs | 15 | 0.1231 | 0.1203 | 0.1263 | 0.1244 | 0.1352 | 0.1216 | 0.1208 | — |
| Two active and four inert inputs | 6 | 0.2534 | 0.2457 | 0.2570 | 0.2473 | 0.2738 | 0.3132 | 0.2775 | — |
| Two active and four inert inputs | 10 | 0.2677 | 0.2642 | 0.2612 | 0.2536 | 0.2810 | 0.2589 | 0.2504 | — |
| Two active and four inert inputs | 15 | 0.3093 | 0.2933 | 0.2841 | 0.2842 | 0.3239 | 0.3301 | 0.2721 | — |
| Six active inputs, covered starts | 6 | 0.3812 | 0.3743 | 0.4105 | 0.3488 | 0.3783 | 0.4118 | 0.3546 | 0.3003 |
| Six active inputs, covered starts | 10 | 0.4571 | 0.3409 | 0.4461 | 0.4594 | 0.4165 | 0.4379 | 0.4382 | 0.3599 |
| Six active inputs, covered starts | 15 | 0.4625 | 0.4363 | 0.4619 | 0.4430 | 0.4490 | 0.4756 | 0.4533 | 0.4015 |
| Six active inputs, confined starts | 6 | 0.4711 | 0.4021 | 0.4501 | 0.4667 | 0.3494 | 0.4510 | 0.4693 | 0.2991 |
| Six active inputs, confined starts | 10 | 0.4351 | 0.3776 | 0.4704 | 0.4450 | 0.3912 | 0.4838 | 0.4508 | 0.3081 |
| Six active inputs, confined starts | 15 | 0.5159 | 0.4968 | 0.5178 | 0.4753 | 0.4679 | 0.5057 | 0.4608 | 0.4319 |

The reported effects apply to the prescribed synthetic phase model, geometry and optimizer. The measured GPSS archive remains a separate replay candidate. [Design](../studies/p5-six-ten-fifteen-paired-starts/DESIGN.md) · [Independent review](../studies/p5-six-ten-fifteen-paired-starts/POST_RUN_REVIEW.md) · [Exact contrast evidence](../studies/p5-six-ten-fifteen-paired-starts/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0107-six-ten-fifteen-paired-starts.zip)
