#!/usr/bin/env python3
"""Per-character rig specs for rigbuild.py. Coordinates are canvas
720x720 (normalized sprites in rigs/norm, made by normalize.py). Claims are coarse
polygons (+ optional color predicates); chains carry the anatomy.
R = the character's screen-left limb (viewer-left), L = viewer-right,
matching the Zero convention (his R wing is viewer-left)."""

FOLD = {"forearm_R": 100, "hand_R": 15, "forearm_L": -100, "hand_L": -15}
RAISE = {"upperarm_R": -60, "forearm_R": -10, "upperarm_L": 60, "forearm_L": 10}
CROUCH = {"thigh_R": 16, "shin_R": -24, "thigh_L": -16, "shin_L": 24,
          "torso": 4, "head": -3, "__dy": 14}

def biped_poses():
    return {"fold": dict(FOLD), "raise": dict(RAISE), "crouch": dict(CROUCH)}

SPECS = {}

# ---------------- DIG (Zero's brother; blue shirt, pink crest, beak open) ----
SPECS["dig"] = dict(
    name="dig", display="Dig", sprite="dig.png",
    source="art/dig-concept-v2.webp (approved solo card)",
    root=(390, 560),
    claims=[
        ("crest", [(250, 10), (340, 10), (350, 90), (270, 95)], "magenta"),
        ("head", [(250, 40), (520, 40), (520, 320), (250, 320)]),
        ("torso", [(250, 300), (530, 300), (545, 580), (245, 580)]),
        ("upperarm_R", [(190, 330), (310, 330), (300, 500), (205, 500)]),
        ("forearm_R", [(200, 480), (300, 480), (285, 580), (205, 580)]),
        ("hand_R", [(195, 555), (290, 555), (280, 630), (200, 630)]),
        ("upperarm_L", [(480, 330), (580, 330), (575, 500), (490, 500)]),
        ("forearm_L", [(485, 480), (578, 480), (575, 560), (495, 560)]),
        ("hand_L", [(490, 535), (578, 535), (575, 610), (500, 610)]),
        ("thigh_R", [(270, 555), (395, 555), (390, 650), (275, 650)]),
        ("shin_R", [(275, 630), (390, 630), (385, 720), (280, 720)]),
        ("thigh_L", [(395, 555), (520, 555), (525, 650), (400, 650)]),
        ("shin_L", [(400, 630), (525, 630), (530, 720), (405, 720)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(280, 370), (248, 488), (228, 562), (218, 605)], radii=[52, 44]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(503, 370), (533, 482), (543, 543), (550, 580)], radii=[46, 40]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(332, 572), (328, 642), (322, 700)], radii=[40]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(458, 572), (462, 642), (468, 700)], radii=[40]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "upperarm_R", "upperarm_L"]},
    completion_into="torso",
    body_parts=["torso", "head", "thigh_R", "thigh_L"],
    tree={"root": ("root", 0), "torso": ("root", 10), "thigh_R": ("root", 5),
          "thigh_L": ("root", 5), "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
          "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
          "head": ("torso", 30), "crest": ("head", 31)},
    pivots={"root": (390, 560), "torso": (390, 560), "head": (390, 300),
            "crest": (390, 300), "upperarm_R": (280, 370), "forearm_R": (248, 488),
            "hand_R": (228, 562), "upperarm_L": (503, 370), "forearm_L": (533, 482),
            "hand_L": (543, 543), "thigh_R": (332, 572), "shin_R": (328, 642),
            "thigh_L": (458, 572), "shin_L": (462, 642)},
    test_poses=biped_poses(),
    notes=["Beak is OPEN in the card: upper/lower are visually separate; "
           "this build keeps the head as one part with the open beak (a "
           "beak split is a drawing job, catalogued in CUTOUT-PROGRAM).",
           "No tail visible in the card pose (behind body); no tail part."],
)

# ---------------- BRINE (pelican; card CROPPED at mid-shorts) ----------------
SPECS["brine"] = dict(
    name="brine", display="Brine", sprite="brine.png",
    source="art/brine-pelican.jpg (approved solo card, CROPPED at shorts)",
    root=(360, 540),
    claims=[
        ("head", [(220, 15), (480, 15), (480, 300), (330, 300), (330, 200), (220, 200)]),
        ("beak_upper", [(330, 110), (620, 110), (620, 230), (330, 230)]),
        ("beak_lower", [(330, 225), (560, 225), (560, 285), (330, 285)]),
        ("torso", [(240, 280), (520, 280), (540, 720), (230, 720)]),
        ("upperarm_R", [(200, 360), (300, 360), (280, 520), (180, 520)], None, "green"),
        ("forearm_R", [(170, 500), (280, 500), (260, 610), (150, 610)], None, "green"),
        ("hand_R", [(140, 590), (265, 590), (255, 680), (145, 680)], None, "green"),
        ("upperarm_L", [(470, 360), (580, 360), (590, 490), (490, 490)], None, "green"),
        ("forearm_L", [(480, 470), (595, 470), (600, 550), (500, 550)], None, "green"),
        ("hand_L", [(495, 530), (605, 530), (610, 590), (510, 590)], None, "green"),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(258, 398), (193, 518), (163, 598), (152, 648)], radii=[52, 46]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(492, 398), (553, 472), (583, 522), (593, 552)], radii=[44, 38]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "upperarm_R", "upperarm_L"]},
    completion_into="torso",
    body_parts=["torso", "head"],
    tree={"root": ("root", 0), "torso": ("root", 10),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
          "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
          "head": ("torso", 30), "beak_upper": ("head", 31),
          "beak_lower": ("head", 32)},
    pivots={"root": (360, 540), "torso": (360, 540), "head": (360, 295),
            "beak_upper": (345, 175), "beak_lower": (345, 245),
            "upperarm_R": (258, 398), "forearm_R": (193, 518), "hand_R": (163, 598),
            "upperarm_L": (492, 398), "forearm_L": (553, 472), "hand_L": (583, 522)},
    test_poses={"fold": {"forearm_R": 95, "forearm_L": -95},
                "raise": {"upperarm_R": -55, "forearm_R": -48, "upperarm_L": 55, "forearm_L": 48},
                "beak_open": {"beak_lower": -12, "head": -3}},
    notes=["PARTIAL BY SOURCE: the approved card is cropped at mid-shorts - "
           "no leg/foot art exists. Leg chains cannot be built or gated; "
           "the rig is head/beak/wings/torso only until a full-body card "
           "exists. Do NOT invent legs.",
           "Beak is two parts (upper/lower+pouch) per RIG-PLAN."],
)

# ---------------- PAKA (mynah; flower LEFT eye, smooth cream lei) ------------
SPECS["paka"] = dict(
    name="paka", display="Paka", sprite="paka.png",
    source="art/paka-female-mynah.jpg (approved solo card)",
    root=(375, 440),
    claims=[
        ("flower", [(255, 15), (350, 15), (350, 105), (255, 105)], "yellow"),
        ("head", [(250, 30), (545, 30), (545, 245), (250, 245)]),
        ("lei", [(270, 195), (490, 195), (490, 290), (270, 290)], "cream"),
        ("upperarm_R", [(155, 248), (312, 248), (312, 458), (155, 458)]),
        ("forearm_R", [(700, 5), (710, 5), (710, 15), (700, 15)]),
        ("hand_R", [(700, 25), (710, 25), (710, 35), (700, 35)]),
        ("upperarm_L", [(448, 248), (560, 248), (560, 458), (448, 458)]),
        ("forearm_L", [(700, 45), (710, 45), (710, 55), (700, 55)]),
        ("hand_L", [(700, 65), (710, 65), (710, 75), (700, 75)]),
        ("torso", [(250, 235), (520, 235), (520, 470), (250, 470)]),
        ("thigh_R", [(275, 440), (385, 440), (380, 550), (280, 550)]),
        ("shin_R", [(275, 530), (385, 530), (380, 720), (270, 720)]),
        ("thigh_L", [(390, 440), (505, 440), (510, 550), (395, 550)]),
        ("shin_L", [(395, 530), (510, 530), (520, 720), (400, 720)]),
        ("tail", [(345, 430), (480, 430), (480, 575), (345, 575)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(295, 265), (225, 340), (262, 420), (278, 442)], radii=[44, 36]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(455, 265), (522, 340), (490, 418), (470, 442)], radii=[44, 36]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(330, 448), (322, 542), (302, 648)], radii=[36]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(448, 448), (455, 542), (468, 648)], radii=[36]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "lei"]},
    completion_into="torso", fill_reach=220,
    body_parts=["torso", "head", "thigh_R", "thigh_L"],
    tree={"root": ("root", 0), "tail": ("root", 2), "torso": ("root", 10),
          "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
          "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
          "head": ("torso", 30), "lei": ("torso", 33), "flower": ("head", 34)},
    pivots={"root": (375, 440), "torso": (375, 440), "tail": (410, 430),
            "head": (375, 238), "lei": (375, 300), "flower": (375, 238),
            "upperarm_R": (295, 265), "forearm_R": (225, 340), "hand_R": (262, 420),
            "upperarm_L": (455, 265), "forearm_L": (522, 340), "hand_L": (490, 418),
            "thigh_R": (330, 448), "shin_R": (322, 542),
            "thigh_L": (448, 448), "shin_L": (455, 542)},
    test_poses={"fold": dict(FOLD), "crouch": dict(CROUCH),
                "raise": {"upperarm_R": -35, "forearm_R": 20,
                          "upperarm_L": 35, "forearm_L": -20}},
    notes=["RAISE BAND LIMIT: her wing roots are thin where they hug the "
           "torso; beyond ~35 deg at the shoulder a background wedge opens "
           "at the wing root. Program fix = a drawn wing-root cap "
           "substitution part (drawing job, catalogued).",
           "Flower sits over her LEFT eye (viewer-left in the front card) - "
           "verified in-card and against canon.",
           "Lei is the SMOOTH CREAM BAND (canon); it is its own part over "
           "the torso so the head can tilt without dragging it."],
)

# ---------------- RON RICO (eyepatch LEFT, monitor LEFT) ---------------------
SPECS["ronrico"] = dict(
    name="ronrico", display="Ron Rico", sprite="ronrico.png",
    source="art/ron-rico-mynah-eyepatch.jpg (approved solo card)",
    root=(370, 500),
    claims=[
        ("eyepatch", [(415, 85), (505, 85), (505, 180), (415, 180)], "black"),
        ("head", [(225, 15), (570, 15), (570, 260), (225, 260)]),
        ("tail", [(320, 470), (490, 470), (490, 600), (320, 600)]),
        ("shirt", [(240, 260), (520, 260), (530, 520), (235, 520)], "orange"),
        ("torso", [(230, 250), (530, 250), (535, 530), (230, 530)]),
        ("upperarm_R", [(120, 270), (270, 270), (255, 390), (130, 390)]),
        ("forearm_R", [(125, 370), (260, 370), (265, 480), (140, 480)]),
        ("hand_R", [(195, 440), (275, 440), (275, 500), (200, 500)]),
        ("upperarm_L", [(460, 270), (600, 270), (600, 390), (470, 390)]),
        ("forearm_L", [(465, 370), (600, 370), (595, 480), (475, 480)]),
        ("hand_L", [(480, 440), (555, 440), (550, 500), (485, 500)]),
        ("thigh_R", [(270, 500), (400, 500), (395, 600), (275, 600)]),
        ("shin_R", [(275, 580), (395, 580), (390, 720), (280, 720)]),
        ("thigh_L", [(400, 500), (520, 500), (525, 600), (405, 600)]),
        ("monitor", [(415, 605), (495, 605), (495, 680), (415, 680)], "grey"),
        ("shin_L", [(405, 580), (525, 580), (530, 720), (410, 720)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(256, 288), (176, 378), (218, 462), (240, 482)], radii=[46, 38]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(464, 288), (554, 376), (518, 458), (498, 478)], radii=[46, 38]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(338, 508), (334, 592), (330, 668)], radii=[38]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(452, 508), (456, 592), (462, 668)], radii=[38]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "shirt"]},
    completion_into="torso",
    body_parts=["torso", "shirt", "head", "thigh_R", "thigh_L"],
    tree={"root": ("root", 0), "tail": ("root", 2), "torso": ("root", 10),
          "shirt": ("torso", 11), "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "monitor": ("shin_L", 7),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
          "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
          "head": ("torso", 30), "eyepatch": ("head", 33)},
    pivots={"root": (370, 500), "torso": (370, 500), "shirt": (370, 500),
            "tail": (405, 480), "head": (352, 252), "eyepatch": (352, 252),
            "monitor": (462, 668),
            "upperarm_R": (256, 288), "forearm_R": (176, 378), "hand_R": (218, 462),
            "upperarm_L": (464, 288), "forearm_L": (554, 376), "hand_L": (518, 458),
            "thigh_R": (338, 508), "shin_R": (334, 592),
            "thigh_L": (452, 508), "shin_L": (456, 592)},
    test_poses={"fold": dict(FOLD), "crouch": dict(CROUCH),
                "raise": {"upperarm_R": -45, "forearm_R": -10,
                          "upperarm_L": 45, "forearm_L": 10}},
    notes=["SHOULDER WEDGE: at raises beyond ~45 deg a small background "
           "wedge opens under the shirt sleeve (the sleeve is shirt art; "
           "the arm rotates out from under it). Program fix = drawn "
           "shoulder-cap substitution (catalogued).",
           "SIDEDNESS (canon locks): eyepatch over HIS LEFT eye - in the "
           "front card it sits viewer-right, verified. Ankle monitor on "
           "HIS LEFT leg (viewer-right), claimed as its own part parented "
           "to shin_L so it can never migrate."],
)

# ---------------- MONA (shared card v3; map excluded as prop) ----------------
SPECS["mona"] = dict(
    name="mona", display="Mona", sprite="mona.png",
    source="art/mona-ika-concept-v3.webp (shared card; Mona separated, map = prop)",
    root=(350, 520),
    exclude=[[(478, 330), (580, 330), (580, 480), (478, 480)]],
    claims=[
        ("flower", [(185, 55), (305, 55), (305, 175), (185, 175)], "red"),
        ("head", [(250, 25), (500, 25), (500, 300), (250, 300)]),
        ("upperarm_R", [(150, 285), (332, 285), (332, 512), (150, 512)]),
        ("forearm_R", [(700, 5), (710, 5), (710, 15), (700, 15)]),
        ("hand_R", [(700, 25), (710, 25), (710, 35), (700, 35)]),
        ("upperarm_L", [(398, 285), (486, 285), (486, 482), (398, 482)]),
        ("forearm_L", [(700, 45), (710, 45), (710, 55), (700, 55)]),
        ("hand_L", [(700, 65), (710, 65), (710, 75), (700, 75)]),
        ("top", [(270, 295), (460, 295), (460, 445), (270, 445)], "yellow"),
        ("shorts", [(260, 425), (470, 425), (470, 545), (260, 545)], "blue"),
        ("torso", [(255, 285), (475, 285), (475, 545), (255, 545)]),
        ("thigh_R", [(262, 515), (368, 515), (362, 618), (268, 618)]),
        ("shin_R", [(268, 600), (362, 600), (358, 720), (272, 720)]),
        ("thigh_L", [(368, 515), (472, 515), (478, 618), (374, 618)]),
        ("shin_L", [(374, 600), (478, 600), (486, 720), (380, 720)]),
        ("tail", [(140, 445), (272, 445), (272, 575), (140, 575)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(295, 300), (190, 395), (252, 478), (275, 498)], radii=[46, 38]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(425, 300), (455, 385), (470, 448), (478, 468)], radii=[42, 34]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(315, 528), (308, 615), (302, 682)], radii=[38]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(420, 528), (428, 615), (438, 682)], radii=[38]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "top"]},
    completion_into="torso", fill_reach=200,
    body_parts=["torso", "top", "shorts", "head", "thigh_R", "thigh_L"],
    tree={"tail": ("root", 2), "torso": ("root", 10), "top": ("torso", 12),
          "shorts": ("torso", 11), "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
          "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
          "head": ("torso", 30), "flower": ("head", 33)},
    pivots={"root": (350, 520), "torso": (350, 520), "top": (350, 520),
            "shorts": (350, 520), "tail": (255, 460), "head": (355, 288),
            "flower": (355, 288)},
    test_poses={"fold": dict(FOLD), "crouch": dict(CROUCH),
                "raise": {"upperarm_R": -40, "forearm_R": 15,
                          "upperarm_L": 40, "forearm_L": -15}},
    notes=["Separated from the shared Mona+Ika card. The map is a PROP "
           "(excluded); her left hand rests at the map's edge - fingertips "
           "that were behind the map are completed, flagged here.",
           "Flower is RED hibiscus over her right side of head (card of record)."],
)

# ---------------- IKA (shared card v3; Mona fragment + map excluded) ---------
SPECS["ika"] = dict(
    name="ika", display="Ika", sprite="ika.png",
    source="art/mona-ika-concept-v3.webp (shared card; Ika separated, map = prop)",
    root=(410, 595),
    exclude=[[(130, 10), (240, 10), (240, 190), (130, 190)],
             [(140, 340), (262, 340), (262, 468), (140, 468)]],
    claims=[
        ("scrunchie", [(408, 168), (502, 168), (502, 258), (408, 258)], "purple"),
        ("head", [(255, 165), (560, 165), (560, 415), (255, 415)]),
        ("upperarm_R", [(238, 420), (345, 420), (345, 575), (238, 575)]),
        ("forearm_R", [(700, 5), (710, 5), (710, 15), (700, 15)]),
        ("hand_R", [(700, 25), (710, 25), (710, 35), (700, 35)]),
        ("upperarm_L", [(462, 420), (580, 420), (580, 545), (462, 545)]),
        ("forearm_L", [(700, 45), (710, 45), (710, 55), (700, 55)]),
        ("hand_L", [(700, 65), (710, 65), (710, 75), (700, 75)]),
        ("shirt", [(290, 415), (560, 415), (560, 610), (290, 610)], "teal"),
        ("belly", [(330, 520), (520, 520), (520, 625), (330, 625)], "white"),
        ("torso", [(285, 410), (565, 410), (565, 640), (285, 640)]),
        ("thigh_R", [(300, 590), (405, 590), (400, 660), (305, 660)]),
        ("shin_R", [(305, 645), (400, 645), (398, 720), (308, 720)]),
        ("thigh_L", [(405, 590), (510, 590), (515, 660), (410, 660)]),
        ("shin_L", [(410, 645), (515, 645), (520, 720), (415, 720)]),
        ("tail", [(508, 468), (566, 468), (566, 570), (508, 570)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(305, 432), (262, 500), (252, 546), (258, 570)], radii=[42, 34]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(488, 432), (540, 480), (514, 522), (486, 534)], radii=[42, 34]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(352, 600), (348, 654), (352, 698)], radii=[34]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(458, 600), (460, 654), (466, 698)], radii=[34]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "shirt"]},
    completion_into="torso", fill_reach=200,
    body_parts=["torso", "shirt", "belly", "head", "thigh_R", "thigh_L"],
    tree={"tail": ("root", 2), "torso": ("root", 10), "shirt": ("torso", 12),
          "belly": ("torso", 11), "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
          "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
          "head": ("torso", 30), "scrunchie": ("head", 33)},
    pivots={"root": (410, 595), "torso": (410, 595), "shirt": (410, 595),
            "belly": (410, 595), "tail": (520, 490), "head": (405, 408),
            "scrunchie": (405, 408)},
    test_poses=biped_poses(),
    notes=["Separated from the shared Mona+Ika card; Mona's head fragment "
           "and the map (prop) excluded by mask. His right hand held the "
           "map's lower edge - covered fingers are completed, flagged.",
           "Beak is open in the card; kept as one head part (split is a "
           "drawing job, catalogued)."],
)

# ---------------- YNI MONGOOSE (shared rig x4; blue = Keone unit) ------------
SPECS["yni"] = dict(
    name="yni", display="YNI mongoose (shared rig)", sprite="yni.png",
    source="art/yni-mongoose-blue-shirt.jpg (solo card, blue shirt)",
    root=(390, 545),
    claims=[
        ("head", [(240, 12), (560, 12), (560, 275), (240, 275)]),
        ("tail", [(125, 468), (268, 468), (268, 632), (125, 632)]),
        ("upperarm_R", [(195, 280), (320, 280), (320, 500), (195, 500)]),
        ("forearm_R", [(185, 480), (310, 480), (300, 560), (195, 560)]),
        ("hand_R", [(185, 535), (300, 535), (295, 585), (190, 585)]),
        ("upperarm_L", [(465, 280), (595, 280), (595, 500), (475, 500)]),
        ("forearm_L", [(475, 480), (598, 480), (595, 560), (485, 560)]),
        ("hand_L", [(480, 535), (598, 535), (595, 585), (490, 585)]),
        ("shirt", [(280, 275), (520, 275), (520, 560), (280, 560)], "blue"),
        ("torso", [(270, 270), (530, 270), (530, 565), (270, 565)]),
        ("thigh_R", [(290, 540), (395, 540), (390, 628), (295, 628)]),
        ("shin_R", [(295, 612), (390, 612), (385, 720), (300, 720)]),
        ("thigh_L", [(395, 540), (505, 540), (510, 628), (400, 628)]),
        ("shin_L", [(400, 612), (510, 612), (515, 720), (405, 720)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(288, 300), (250, 396), (262, 464), (276, 492)], radii=[40, 32]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(476, 300), (520, 396), (508, 464), (494, 492)], radii=[40, 32]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(342, 552), (338, 622), (330, 684)], radii=[36]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(450, 552), (456, 622), (466, 684)], radii=[36]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "shirt"]},
    completion_into="torso", fill_reach=120,
    body_parts=["torso", "shirt", "head", "thigh_R", "thigh_L"],
    tree={"tail": ("root", 2), "torso": ("root", 10), "shirt": ("torso", 11),
          "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
          "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
          "head": ("torso", 30)},
    pivots={"root": (390, 545), "torso": (390, 545), "shirt": (390, 545),
            "tail": (255, 490), "head": (390, 268)},
    test_poses={"fold": dict(FOLD), "crouch": dict(CROUCH),
                "raise": {"upperarm_R": -38, "forearm_R": 25,
                          "upperarm_L": 38, "forearm_L": -25}},
    notes=["The solo card is HATLESS (the straw hat lives on the group "
           "card's leftmost mongoose - a variant accessory, not part of "
           "this rig).",
           "ONE mongoose rig serves all four YNI Guyz (Keone, Ku, Kimo, "
           "Kainoa) with shirt-color overlays - built from the blue-shirt "
           "solo card. Name<->color mapping is Ryan's open call; the rig "
           "itself is color-agnostic below the shirt overlay."],
)

# ---------------- GREAT MANX (muumuu; tailless by canon) ---------------------
SPECS["manx"] = dict(
    name="manx", display="The Great Manx", sprite="manx.png",
    source="art/great-manx-card-v1.webp (approved solo card)",
    root=(355, 615),
    claims=[
        ("head", [(235, 15), (480, 15), (480, 215), (235, 215)]),
        ("upperarm_R", [(140, 230), (275, 230), (265, 430), (130, 430)], None, "yellow"),
        ("forearm_R", [(125, 410), (260, 410), (250, 480), (130, 480)], None, "yellow"),
        ("hand_R", [(125, 455), (255, 455), (250, 510), (130, 510)], None, "yellow"),
        ("upperarm_L", [(500, 215), (630, 215), (630, 330), (505, 330)], None, "yellow"),
        ("forearm_L", [(540, 130), (632, 130), (632, 260), (545, 260)], None, "yellow"),
        ("hand_L", [(545, 105), (632, 105), (632, 175), (550, 175)], None, "yellow"),
        ("muumuu", [(130, 225), (600, 225), (605, 645), (125, 645)], "purple"),
        ("torso", [(150, 200), (580, 200), (590, 665), (140, 665)]),
        ("thigh_R", [(240, 600), (360, 600), (355, 672), (245, 672)]),
        ("shin_R", [(245, 655), (355, 655), (350, 720), (250, 720)]),
        ("thigh_L", [(370, 600), (490, 600), (495, 672), (375, 672)]),
        ("shin_L", [(375, 655), (495, 655), (500, 720), (380, 720)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(250, 242), (186, 332), (164, 422), (158, 462)], radii=[44, 36]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(542, 238), (586, 256), (598, 204), (604, 158)], radii=[40, 32]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(300, 622), (296, 664), (292, 698)], radii=[30]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(432, 622), (436, 664), (442, 698)], radii=[30]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "muumuu"]},
    completion_into="muumuu", fill_reach=160,
    body_parts=["muumuu", "torso", "head", "thigh_R", "thigh_L"],
    tree={"torso": ("root", 9), "muumuu": ("torso", 10),
          "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
          "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
          "head": ("torso", 30)},
    pivots={"root": (355, 615), "torso": (355, 615), "muumuu": (355, 615),
            "head": (355, 208)},
    test_poses={"fold": {"forearm_R": 95, "forearm_L": -30},
                "raise": {"upperarm_R": -50, "upperarm_L": 25, "forearm_L": -35},
                "crouch": dict(CROUCH)},
    notes=["NO TAIL PART - the Manx is tailless; canon-correct, not a gap.",
           "Muumuu is the completion surface (torso + dress as one "
           "garment system); her raised left paw carries the V-sign - "
           "fingers are part of hand_L."],
)

# ---------------- CAT RIG (Country; shared x4 Meouii Cats) -------------------
SPECS["cat"] = dict(
    name="cat", display="Meouii cat (shared rig, Country unit)", sprite="cat.png",
    source="art/country-black-cat.jpg (solo card; shared cat skeleton)",
    root=(390, 545),
    claims=[
        ("head", [(245, 12), (535, 12), (535, 268), (245, 268)]),
        ("tail", [(125, 412), (268, 412), (268, 568), (125, 568)]),
        ("upperarm_R", [(205, 278), (330, 278), (320, 400), (200, 400)]),
        ("forearm_R", [(195, 385), (320, 385), (325, 480), (210, 480)]),
        ("hand_R", [(225, 445), (330, 445), (330, 505), (230, 505)]),
        ("upperarm_L", [(455, 278), (585, 278), (590, 400), (460, 400)]),
        ("forearm_L", [(460, 385), (590, 385), (585, 480), (465, 480)]),
        ("hand_L", [(455, 445), (560, 445), (555, 505), (460, 505)]),
        ("shorts", [(252, 452), (532, 452), (532, 574), (252, 574)], "cream_loose"),
        ("torso", [(255, 268), (530, 268), (535, 560), (260, 560)]),
        ("thigh_R", [(285, 540), (395, 540), (390, 632), (290, 632)]),
        ("shin_R", [(290, 618), (390, 618), (385, 720), (295, 720)]),
        ("thigh_L", [(395, 540), (505, 540), (510, 632), (400, 632)]),
        ("shin_L", [(400, 618), (510, 618), (515, 720), (405, 720)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(296, 288), (226, 388), (256, 468), (280, 490)], radii=[44, 36]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(480, 288), (548, 388), (518, 468), (494, 490)], radii=[44, 36]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(340, 552), (338, 626), (334, 692)], radii=[36]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(450, 552), (452, 626), (458, 692)], radii=[36]),
    ],
    neck_skirt={"head": "head", "under": ["torso"]},
    completion_into="torso", fill_reach=200,
    body_parts=["torso", "shorts", "head", "thigh_R", "thigh_L"],
    tree={"tail": ("root", 2), "torso": ("root", 10), "shorts": ("torso", 11),
          "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
          "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
          "head": ("torso", 30)},
    pivots={"root": (390, 545), "torso": (390, 545), "shorts": (390, 545),
            "tail": (255, 470), "head": (390, 264)},
    test_poses=biped_poses(),
    notes=["ONE cat rig serves all four Meouii Cats as colorway overlays "
           "(black/white shorts = Country unit of record, from his solo "
           "card). The group card's scenic background cannot be extracted "
           "cleanly, so the solo card is the anchor - per the Style "
           "Anchor Rule."],
)

# ---------------- ERV (cane toad; tank + floral shorts) ----------------------
SPECS["erv"] = dict(
    name="erv", display="Erv", sprite="erv.png",
    source="art/erv-cane-toad.jpg (approved solo card)",
    root=(360, 500),
    claims=[
        ("head", [(180, 55), (530, 55), (530, 330), (180, 330)]),
        ("upperarm_R", [(125, 320), (260, 320), (250, 480), (120, 480)]),
        ("forearm_R", [(115, 460), (250, 460), (245, 590), (120, 590)]),
        ("hand_R", [(120, 570), (250, 570), (245, 650), (125, 650)]),
        ("upperarm_L", [(455, 320), (595, 320), (595, 480), (460, 480)]),
        ("forearm_L", [(460, 460), (595, 460), (590, 590), (465, 590)]),
        ("hand_L", [(460, 570), (590, 570), (585, 650), (465, 650)]),
        ("tank", [(240, 330), (480, 330), (480, 520), (240, 520)], "cream_loose"),
        ("shorts", [(118, 490), (515, 490), (515, 582), (118, 582)], None, "first"),
        ("torso", [(200, 320), (520, 320), (520, 560), (200, 560)]),
        ("thigh_R", [(235, 545), (365, 545), (360, 640), (240, 640)]),
        ("shin_R", [(240, 625), (360, 625), (355, 720), (245, 720)]),
        ("thigh_L", [(365, 545), (495, 545), (500, 640), (370, 640)]),
        ("shin_L", [(370, 625), (500, 625), (505, 720), (375, 720)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(232, 348), (178, 468), (168, 578), (172, 622)], radii=[50, 42]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(478, 348), (540, 468), (548, 578), (544, 622)], radii=[50, 42]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(300, 556), (296, 634), (292, 692)], radii=[40]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(430, 556), (434, 634), (440, 692)], radii=[40]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "tank"], "px": 18},
    completion_into="torso", fill_reach=120,
    body_parts=["torso", "tank", "shorts", "head", "thigh_R", "thigh_L"],
    tree={"torso": ("root", 10), "tank": ("torso", 12), "shorts": ("torso", 11),
          "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
          "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
          "head": ("torso", 30)},
    pivots={"root": (360, 500), "torso": (360, 500), "tank": (360, 500),
            "shorts": (360, 500), "head": (355, 322)},
    test_poses=biped_poses(),
    notes=["Toad proportions: head sits low on the torso (no visible neck) "
           "- the neck skirt is widened to 18px to seal the head joint."],
)

# ---------------- HARMONY (frog; arms CROSSED at rest) -----------------------
SPECS["harmony"] = dict(
    name="harmony", display="Harmony", sprite="harmony.png",
    source="art/harmony-card-v1.webp (approved solo card)",
    root=(360, 480),
    claims=[
        ("head", [(235, 55), (520, 55), (520, 265), (235, 265)]),
        ("upperarm_R", [(255, 260), (375, 260), (375, 400), (255, 400)]),
        ("forearm_R", [(260, 330), (480, 330), (485, 415), (265, 415)]),
        ("hand_R", [(430, 335), (520, 335), (520, 410), (435, 410)]),
        ("upperarm_L", [(375, 260), (505, 260), (505, 400), (380, 400)]),
        ("forearm_L", [(245, 345), (470, 345), (475, 425), (250, 425)]),
        ("hand_L", [(240, 350), (330, 350), (330, 425), (245, 425)]),
        ("tank", [(255, 300), (490, 300), (490, 470), (255, 470)], "red"),
        ("torso", [(245, 255), (500, 255), (500, 490), (245, 490)]),
        ("thigh_R", [(262, 470), (368, 470), (362, 580), (268, 580)]),
        ("shin_R", [(268, 565), (362, 565), (356, 720), (262, 720)]),
        ("thigh_L", [(368, 470), (478, 470), (482, 580), (374, 580)]),
        ("shin_L", [(374, 565), (482, 565), (488, 720), (380, 720)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(300, 285), (330, 345), (440, 368), (478, 375)], radii=[40, 32]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(445, 285), (415, 352), (305, 382), (268, 388)], radii=[40, 32]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(315, 482), (310, 572), (300, 668)], radii=[36]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(425, 482), (428, 572), (434, 668)], radii=[36]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "tank"]},
    completion_into="torso", fill_reach=90,
    body_parts=["torso", "tank", "head", "thigh_R", "thigh_L"],
    tree={"torso": ("root", 10), "tank": ("torso", 11),
          "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 24), "upperarm_L": ("torso", 18),
          "forearm_L": ("upperarm_L", 19), "hand_L": ("forearm_L", 23),
          "head": ("torso", 30)},
    pivots={"root": (360, 480), "torso": (360, 480), "tank": (360, 480),
            "head": (362, 258)},
    test_poses={"sway": {"forearm_R": 18, "forearm_L": -18, "head": 3},
                "uncross_R": {"upperarm_R": -28, "forearm_R": 45, "hand_R": 15},
                "uncross_L": {"upperarm_L": 28, "forearm_L": -45, "hand_L": -15},
                "crouch": dict(CROUCH)},
    pose_overrides={"uncross_R": "forearm_R/hand_R ride ABOVE forearm_L "
                      "(z 21/24 vs 19/23 in rest stack - already the rest "
                      "order; recorded so the manifest states it)",
                    "uncross_L": "same stack as rest; L chain stays below R "
                      "chain at the crossing point"},
    notes=["REST POSE IS ARMS-CROSSED: the chains are cut along the folded "
           "paths (R arm passes over L at the chest - see the layer "
           "manifest: R chain z 20-24 sits above L chain z 18-23 at the "
           "crossing). Uncrossing rotates the folded chains out; torso "
           "completion (fill_reach 220) rebuilds the tank top behind them."],
)

# ---------------- CHARLEY (tuna; vertical fish rig) ---------------------------
SPECS["charley"] = dict(
    name="charley", display="Toothpick Charley", sprite="charley.png",
    source="art/charley-johnny-concept-v2.webp (shared card; Charley separated)",
    root=(360, 430),
    claims=[
        ("hat", [(300, 25), (520, 25), (520, 165), (300, 165)], "black"),
        ("head", [(250, 120), (580, 120), (580, 330), (250, 330)]),
        ("fin_dorsal", [(175, 200), (290, 200), (290, 430), (175, 430)]),
        ("body_upper", [(190, 300), (540, 300), (540, 500), (190, 500)]),
        ("body_lower", [(190, 480), (500, 480), (500, 640), (190, 640)]),
        ("fin_pec_R", [(255, 330), (360, 330), (360, 470), (255, 470)]),
        ("fin_pec_L", [(415, 360), (490, 360), (490, 490), (415, 490)]),
        ("tail_fin", [(155, 560), (410, 560), (410, 720), (155, 720)]),
    ],
    chains=[
        dict(name="body", parts=["body_lower", "body_upper"],
             joints=[(348, 600), (350, 495), (360, 320), (365, 180)], radii=[70, 60], band=55),
    ],
    neck_skirt={"head": "head", "under": ["body_upper"], "px": 16},
    completion_into="body_upper", fill_reach=80,
    body_parts=["body_upper", "body_lower", "head"],
    tree={"fin_dorsal": ("body_upper", 2), "body_lower": ("root", 8),
          "body_upper": ("body_lower", 10), "tail_fin": ("body_lower", 4),
          "fin_pec_R": ("body_upper", 20), "fin_pec_L": ("body_upper", 20),
          "head": ("body_upper", 30), "hat": ("head", 33)},
    pivots={"root": (360, 430), "body_lower": (348, 600), "body_upper": (350, 495),
            "tail_fin": (348, 600), "fin_dorsal": (280, 320),
            "fin_pec_R": (300, 350), "fin_pec_L": (445, 380),
            "head": (370, 322), "hat": (370, 322)},
    test_poses={"bend_R": {"body_upper": -6, "head": -4, "tail_fin": 5},
                "bend_L": {"body_upper": 6, "head": 4, "tail_fin": -5},
                "fin_wave": {"fin_pec_R": 25, "fin_pec_L": -25, "body_upper": -3}},
    notes=["BEND BAND LIMIT: rigid-part FK on a wide two-segment body "
           "holds to about +/-6 deg at the waist; beyond that a corner "
           "wedge opens (the professional fix is a mesh deformer or "
           "drawn bend substitutions - named program requirement in "
           "CUTOUT-PROGRAM). His screen business is upright posturing "
           "and fin gestures, inside the band.",
           "FISH RIG: no arms/legs - the body is a two-segment chain "
           "(upper/lower) with the tail fin as the base segment's tip, "
           "pectoral fins as flappers, dorsal fin fixed to the back. "
           "The fedora is its own part on the head. The toothpick in his "
           "mouth is part of the head art (too thin to separate)."],
)

# ---------------- JOHNNY CONURE (small parrot) --------------------------------
SPECS["johnny"] = dict(
    name="johnny", display="Johnny Conure", sprite="johnny.png",
    source="art/charley-johnny-concept-v2.webp (shared card; Johnny separated)",
    root=(360, 470),
    claims=[
        ("pompadour", [(395, 15), (590, 15), (590, 160), (395, 160)], "black"),
        ("head", [(300, 100), (590, 100), (590, 330), (300, 330)]),
        ("wing_R", [(230, 300), (420, 300), (420, 560), (230, 560)]),
        ("tail", [(120, 480), (330, 480), (330, 660), (120, 660)]),
        ("torso", [(300, 300), (560, 300), (560, 590), (300, 590)]),
        ("thigh_R", [(330, 560), (430, 560), (425, 640), (335, 640)]),
        ("shin_R", [(335, 625), (425, 625), (420, 720), (340, 720)]),
        ("thigh_L", [(430, 560), (530, 560), (535, 640), (435, 640)]),
        ("shin_L", [(435, 625), (535, 625), (540, 720), (440, 720)]),
    ],
    chains=[
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(380, 572), (378, 632), (376, 692)], radii=[30]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(482, 572), (484, 632), (486, 692)], radii=[30]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "wing_R"]},
    completion_into="torso", fill_reach=100, complete_parts=["wing_R"],
    body_parts=["torso", "head", "thigh_R", "thigh_L"],
    tree={"tail": ("root", 2), "torso": ("root", 10),
          "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "wing_R": ("torso", 20), "head": ("torso", 30),
          "pompadour": ("head", 33)},
    pivots={"root": (360, 470), "torso": (360, 470), "tail": (300, 500),
            "wing_R": (330, 330), "head": (420, 322), "pompadour": (420, 322)},
    test_poses={"wing_flap": {"wing_R": -28, "head": 4},
                "wing_raise": {"wing_R": 30, "head": -4},
                "crouch": dict(CROUCH)},
    notes=["His folded wing is ONE part (it lies flat along the body in "
           "the card; a split wing chain needs a drawn open-wing "
           "substitution - catalogued). Red chest patch rides the torso."],
)

# ---------------- IAU (boar) --------------------------------------------------
SPECS["iau"] = dict(
    name="iau", display="Iau", sprite="iau.png",
    source="art/iau-boar-card-v1.jpg (approved solo card)",
    root=(360, 470),
    claims=[
        ("necklace", [(215, 195), (475, 195), (475, 320), (215, 320)], "cream_loose"),
        ("head", [(220, 15), (640, 15), (640, 320), (220, 320)]),
        ("tail", [(75, 400), (190, 400), (190, 520), (75, 520)]),
        ("upperarm_R", [(120, 300), (260, 300), (250, 450), (115, 450)]),
        ("forearm_R", [(110, 435), (250, 435), (245, 540), (115, 540)]),
        ("hand_R", [(115, 520), (250, 520), (245, 585), (120, 585)]),
        ("upperarm_L", [(480, 300), (640, 300), (640, 450), (490, 450)]),
        ("forearm_L", [(490, 435), (640, 435), (635, 540), (495, 540)]),
        ("hand_L", [(490, 520), (635, 520), (630, 585), (495, 585)]),
        ("torso", [(190, 290), (560, 290), (560, 560), (190, 560)]),
        ("thigh_R", [(230, 535), (365, 535), (360, 635), (235, 635)]),
        ("shin_R", [(235, 620), (360, 620), (355, 720), (240, 720)]),
        ("thigh_L", [(365, 535), (505, 535), (510, 635), (370, 635)]),
        ("shin_L", [(370, 620), (510, 620), (515, 720), (375, 720)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(238, 330), (172, 442), (168, 532), (174, 568)], radii=[48, 40]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(505, 330), (572, 442), (576, 532), (570, 568)], radii=[48, 40]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(298, 548), (294, 628), (290, 690)], radii=[40]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(438, 548), (442, 628), (448, 690)], radii=[40]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "necklace"], "px": 18},
    completion_into="torso", fill_reach=45,
    body_parts=["torso", "head", "thigh_R", "thigh_L"],
    tree={"tail": ("root", 2), "torso": ("root", 10),
          "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
          "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
          "head": ("torso", 30), "necklace": ("torso", 32)},
    pivots={"root": (360, 470), "torso": (360, 470), "tail": (180, 430),
            "head": (360, 308), "necklace": (360, 470)},
    test_poses={"fold": dict(FOLD), "crouch": dict(CROUCH),
                "raise": {"upperarm_R": -35, "forearm_R": 30,
                          "upperarm_L": 35, "forearm_L": -30}},
    notes=["Shell necklace is its own part over the torso (rides the "
           "chest, not the head). Tusks are part of the head art."],
)

# ---------------- BLOCK (dog rig unit 1; arms CROSSED) ------------------------
SPECS["block"] = dict(
    name="block", display="Block", sprite="block.png",
    source="art/block-card-v1.webp (approved solo card)",
    root=(360, 480),
    claims=[
        ("head", [(225, 15), (500, 15), (500, 245), (225, 245)]),
        ("upperarm_R", [(155, 235), (290, 235), (285, 380), (150, 380)]),
        ("forearm_R", [(240, 300), (520, 300), (525, 385), (245, 385)]),
        ("hand_R", [(460, 305), (560, 305), (560, 385), (465, 385)]),
        ("upperarm_L", [(420, 235), (565, 235), (570, 380), (425, 380)]),
        ("forearm_L", [(190, 315), (480, 315), (485, 400), (195, 400)]),
        ("hand_L", [(155, 320), (260, 320), (260, 400), (160, 400)]),
        ("tank", [(230, 260), (500, 260), (500, 470), (230, 470)], "green"),
        ("torso", [(215, 240), (515, 240), (515, 490), (215, 490)]),
        ("thigh_R", [(225, 465), (360, 465), (355, 580), (230, 580)]),
        ("shin_R", [(230, 565), (355, 565), (350, 720), (235, 720)]),
        ("thigh_L", [(360, 465), (500, 465), (505, 580), (365, 580)]),
        ("shin_L", [(365, 565), (505, 565), (510, 720), (370, 720)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(262, 262), (300, 322), (455, 338), (505, 345)], radii=[42, 34]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(462, 262), (425, 330), (268, 355), (215, 360)], radii=[42, 34]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(292, 478), (290, 572), (288, 668)], radii=[38]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(432, 478), (434, 572), (438, 668)], radii=[38]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "tank"]},
    completion_into="torso", fill_reach=90,
    body_parts=["torso", "tank", "head", "thigh_R", "thigh_L"],
    tree={"torso": ("root", 10), "tank": ("torso", 11),
          "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 24), "upperarm_L": ("torso", 18),
          "forearm_L": ("upperarm_L", 19), "hand_L": ("forearm_L", 23),
          "head": ("torso", 30)},
    pivots={"root": (360, 480), "torso": (360, 480), "tank": (360, 480),
            "head": (360, 240)},
    test_poses={"sway": {"forearm_R": 15, "forearm_L": -15, "head": 3},
                "uncross_R": {"upperarm_R": -25, "forearm_R": 40},
                "uncross_L": {"upperarm_L": 25, "forearm_L": -40},
                "crouch": dict(CROUCH)},
    notes=["REST POSE IS ARMS-CROSSED (R chain over L at the chest, "
           "z 20-24 over 18-23 - see layer manifest). ONE dog skeleton "
           "serves Block & Tackle; this is the Block unit (heavier build)."],
)

# ---------------- TACKLE (dog rig unit 2; hands on hips) ----------------------
SPECS["tackle"] = dict(
    name="tackle", display="Tackle", sprite="tackle.png",
    source="art/tackle-card-v1.webp (approved solo card)",
    root=(360, 480),
    claims=[
        ("head", [(255, 15), (500, 15), (500, 250), (255, 250)]),
        ("tail", [(150, 330), (240, 330), (240, 430), (150, 430)]),
        ("upperarm_R", [(180, 250), (320, 250), (310, 390), (175, 390)]),
        ("forearm_R", [(170, 375), (315, 375), (320, 480), (180, 480)]),
        ("hand_R", [(215, 445), (325, 445), (325, 505), (220, 505)]),
        ("upperarm_L", [(420, 250), (570, 250), (575, 390), (430, 390)]),
        ("forearm_L", [(425, 375), (575, 375), (570, 480), (435, 480)]),
        ("hand_L", [(425, 445), (535, 445), (530, 505), (430, 505)]),
        ("tank", [(270, 265), (490, 265), (490, 475), (270, 475)], "green"),
        ("torso", [(250, 250), (510, 250), (510, 490), (250, 490)]),
        ("thigh_R", [(235, 465), (365, 465), (360, 580), (240, 580)]),
        ("shin_R", [(240, 565), (360, 565), (355, 720), (245, 720)]),
        ("thigh_L", [(365, 465), (500, 465), (505, 580), (370, 580)]),
        ("shin_L", [(370, 565), (505, 565), (510, 720), (375, 720)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(288, 275), (215, 382), (248, 462), (272, 482)], radii=[44, 36]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(455, 275), (535, 382), (502, 462), (478, 482)], radii=[44, 36]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(300, 478), (296, 572), (292, 668)], radii=[38]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(435, 478), (438, 572), (444, 668)], radii=[38]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "tank"]},
    completion_into="torso", fill_reach=60,
    body_parts=["torso", "tank", "head", "thigh_R", "thigh_L"],
    tree={"tail": ("root", 2), "torso": ("root", 10), "tank": ("torso", 11),
          "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
          "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
          "head": ("torso", 30)},
    pivots={"root": (360, 480), "torso": (360, 480), "tank": (360, 480),
            "tail": (230, 350), "head": (375, 245)},
    test_poses=biped_poses(),
    notes=["Dog skeleton unit 2 (leaner build) on the shared Block & "
           "Tackle skeleton."],
)

# ---------------- LULU (lab; dog skeleton, own masks) --------------------------
SPECS["lulu"] = dict(
    name="lulu", display="Lulu", sprite="lulu.png",
    source="art/lulu-card-v1.webp (approved solo card)",
    root=(365, 490),
    claims=[
        ("head", [(265, 15), (555, 15), (555, 255), (265, 255)]),
        ("tail", [(150, 500), (290, 500), (290, 600), (150, 600)]),
        ("upperarm_R", [(225, 270), (345, 270), (335, 400), (215, 400)]),
        ("forearm_R", [(210, 385), (340, 385), (345, 485), (220, 485)]),
        ("hand_R", [(245, 450), (350, 450), (350, 510), (250, 510)]),
        ("upperarm_L", [(440, 270), (565, 270), (570, 400), (450, 400)]),
        ("forearm_L", [(445, 385), (570, 385), (565, 485), (455, 485)]),
        ("hand_L", [(450, 450), (560, 450), (555, 510), (455, 510)]),
        ("shirt", [(262, 248), (538, 248), (538, 505), (262, 505)], None, "first"),
        ("torso", [(255, 250), (540, 250), (540, 510), (255, 510)]),
        ("thigh_R", [(275, 485), (395, 485), (390, 595), (280, 595)]),
        ("shin_R", [(280, 580), (390, 580), (385, 720), (285, 720)]),
        ("thigh_L", [(395, 485), (515, 485), (520, 595), (400, 595)]),
        ("shin_L", [(400, 580), (520, 580), (525, 720), (405, 720)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(310, 292), (240, 392), (268, 465), (292, 485)], radii=[44, 36]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(472, 292), (538, 392), (510, 465), (486, 485)], radii=[44, 36]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(335, 498), (330, 588), (326, 678)], radii=[38]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(455, 498), (458, 588), (464, 678)], radii=[38]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "shirt"]},
    completion_into="torso", fill_reach=60,
    body_parts=["torso", "shirt", "head", "thigh_R", "thigh_L"],
    tree={"tail": ("root", 2), "torso": ("root", 10), "shirt": ("torso", 11),
          "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
          "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
          "head": ("torso", 30)},
    pivots={"root": (365, 490), "torso": (365, 490), "shirt": (365, 490),
            "tail": (275, 520), "head": (400, 250)},
    test_poses=biped_poses(),
    notes=["Dog skeleton with Lulu's own masks (floral shirt, tail out)."],
)

# ---------------- TOASTER ALTON (goat; pork pie + tie ONLY) -------------------
SPECS["alton"] = dict(
    name="alton", display="Toaster Alton", sprite="alton.png",
    source="art/toaster-alton-card-v3-CANDIDATE.webp (pork pie + tie, no suit - the corrected spec)",
    root=(350, 480),
    claims=[
        ("hat", [(170, 30), (490, 30), (490, 150), (170, 150)], "black"),
        ("horns", [(150, 15), (500, 15), (500, 140), (150, 140)], "cream_loose"),
        ("head", [(190, 90), (490, 90), (490, 330), (190, 330)]),
        ("tie", [(265, 260), (340, 260), (340, 470), (265, 470)], "black"),
        ("upperarm_R", [(150, 320), (280, 320), (270, 470), (145, 470)]),
        ("forearm_R", [(140, 455), (270, 455), (265, 560), (145, 560)]),
        ("hand_R", [(140, 540), (265, 540), (260, 605), (145, 605)]),
        ("upperarm_L", [(400, 300), (560, 300), (565, 420), (410, 420)]),
        ("forearm_L", [(470, 240), (580, 240), (580, 360), (475, 360)]),
        ("hand_L", [(480, 175), (580, 175), (580, 260), (485, 260)]),
        ("torso", [(200, 300), (460, 300), (460, 520), (200, 520)]),
        ("thigh_R", [(215, 500), (330, 500), (325, 605), (220, 605)]),
        ("shin_R", [(220, 590), (325, 590), (320, 720), (225, 720)]),
        ("thigh_L", [(330, 500), (450, 500), (455, 605), (335, 605)]),
        ("shin_L", [(335, 590), (455, 590), (460, 720), (340, 720)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(252, 345), (185, 462), (178, 552), (182, 588)], radii=[44, 36]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(428, 322), (512, 292), (528, 232), (532, 200)], radii=[42, 34]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(272, 512), (268, 598), (264, 682)], radii=[36]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(390, 512), (394, 598), (400, 682)], radii=[36]),
    ],
    neck_skirt={"head": "head", "under": ["torso"]},
    completion_into="torso", fill_reach=140,
    body_parts=["torso", "head", "thigh_R", "thigh_L"],
    tree={"torso": ("root", 10),
          "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
          "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
          "head": ("torso", 30), "horns": ("head", 31), "hat": ("head", 34),
          "tie": ("torso", 32)},
    pivots={"root": (350, 480), "torso": (350, 480), "head": (330, 322),
            "horns": (330, 322), "hat": (330, 322), "tie": (330, 322)},
    test_poses={"fold": {"forearm_R": 95, "forearm_L": -25},
                "raise": {"upperarm_R": -50, "upperarm_L": -18, "forearm_L": 20},
                "crouch": dict(CROUCH)},
    notes=["Wardrobe lock: pork-pie hat + tie ONLY, no suit/shirt - the "
           "v3 CANDIDATE card matches the corrected spec. Card approval "
           "status is Ryan's to confirm (filename still says CANDIDATE); "
           "the rig is built so it is ready the moment he rules.",
           "His left arm rests RAISED (hoof up, performing pose); the "
           "chain follows the raised path."],
)

# ================= GOLD STARS (all cards CANDIDATE; instruments = props) =====
def _gs(name, display, sprite, source, root, claims, chains, tree, pivots,
        poses, notes, skirt_under, comp_into="torso", body=("torso", "head"),
        reach=160):
    SPECS[name] = dict(
        name=name, display=display, sprite=sprite, source=source, root=root,
        claims=claims, chains=chains, tree=tree, pivots=pivots,
        neck_skirt={"head": "head", "under": skirt_under},
        completion_into=comp_into, fill_reach=reach,
        body_parts=list(body), test_poses=poses, notes=notes)

_GS_TREE = {"torso": ("root", 10), "thigh_R": ("root", 5), "thigh_L": ("root", 5),
            "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
            "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
            "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
            "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
            "head": ("torso", 30), "tie": ("torso", 32)}
_GS_LEGS = [dict(name="leg_R", parts=["thigh_R", "shin_R"],
                 joints=[(0, 0), (0, 0), (0, 0)], radii=[36])]  # placeholder, replaced below

def _legs(hipR, hipL, knee_dy=95, ank_dy=185):
    return [
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[hipR, (hipR[0], hipR[1] + knee_dy), (hipR[0], hipR[1] + ank_dy)], radii=[36]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[hipL, (hipL[0], hipL[1] + knee_dy), (hipL[0], hipL[1] + ank_dy)], radii=[36]),
    ]

def _leg_claims(x0, x1, y0):
    return [
        ("thigh_R", [(x0, y0), ((x0 + x1) // 2, y0), ((x0 + x1) // 2, y0 + 105), (x0, y0 + 105)]),
        ("shin_R", [(x0, y0 + 95), ((x0 + x1) // 2, y0 + 95), ((x0 + x1) // 2, 720), (x0, 720)]),
        ("thigh_L", [((x0 + x1) // 2, y0), (x1, y0), (x1, y0 + 105), ((x0 + x1) // 2, y0 + 105)]),
        ("shin_L", [((x0 + x1) // 2, y0 + 95), (x1, y0 + 95), (x1, 720), ((x0 + x1) // 2, 720)]),
    ]

_PLAY = {"bob": {"head": 3, "torso": 2}, "step": {"thigh_R": 10, "thigh_L": -10,
        "shin_R": -8, "shin_L": 8}}

# ---- Gold Stars BASS (black goat, long beard; bass guitar = prop) ----
_gs("gsbass", "Gold Stars - Bass", "gsbass.png",
    "art/goldstars-bass-card-v2-CANDIDATE.webp (CANDIDATE card)",
    (360, 500),
    [("head", [(240, 15), (510, 15), (510, 260), (240, 260)]),
     ("tie", [(330, 240), (385, 240), (385, 360), (330, 360)], "white"),
     ("upperarm_R", [(215, 270), (330, 270), (320, 380), (210, 380)]),
     ("forearm_R", [(165, 240), (280, 240), (275, 340), (170, 340)]),
     ("hand_R", [(150, 225), (235, 225), (235, 300), (155, 300)]),
     ("upperarm_L", [(420, 280), (540, 280), (545, 400), (430, 400)]),
     ("forearm_L", [(420, 380), (540, 380), (540, 470), (425, 470)]),
     ("hand_L", [(415, 400), (500, 400), (500, 480), (420, 480)]),
     ("torso", [(250, 250), (510, 250), (515, 520), (250, 520)])] +
    _leg_claims(255, 505, 505),
    [dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
          joints=[(300, 295), (238, 322), (198, 285), (178, 258)], radii=[40, 30]),
     dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
          joints=[(455, 300), (478, 385), (462, 432), (455, 455)], radii=[40, 30])] +
    _legs((318, 515), (442, 515)),
    dict(_GS_TREE), {"root": (360, 500), "torso": (360, 500), "head": (368, 252),
                     "tie": (368, 300)},
    {"strum": {"forearm_L": 12, "head": -2}, "bob": {"head": 3, "torso": 2},
     "step": {"thigh_R": 10, "thigh_L": -10, "shin_R": -8, "shin_L": 8}},
    ["CANDIDATE card - approval is Ryan's call; rig built ready.",
     "The bass guitar is a PROP (excluded by mask); the body behind it "
     "is completed and flagged. Grip points: hand_R on the neck, "
     "hand_L at the body - the prop parents to hand_L in layout."],
    ["torso"], reach=200)
SPECS["gsbass"]["exclude"] = [[(140, 210), (235, 205), (565, 425), (570, 505),
                               (470, 525), (150, 295)]]

# ---- Gold Stars GUITAR (spotted pygmy goat; red guitar = prop) ----
_gs("gsguitar", "Gold Stars - Guitar", "gsguitar.png",
    "art/goldstars-guitar-card-v2-CANDIDATE.webp (CANDIDATE card)",
    (355, 490),
    [("head", [(170, 15), (470, 15), (470, 260), (170, 260)]),
     ("tie", [(295, 235), (350, 235), (350, 340), (295, 340)], "white"),
     ("upperarm_R", [(180, 270), (310, 270), (300, 400), (175, 400)]),
     ("forearm_R", [(280, 380), (430, 380), (435, 480), (290, 480)]),
     ("hand_R", [(330, 410), (430, 410), (430, 485), (335, 485)]),
     ("upperarm_L", [(400, 250), (540, 250), (545, 350), (410, 350)]),
     ("forearm_L", [(470, 250), (590, 250), (595, 330), (480, 330)]),
     ("hand_L", [(505, 255), (600, 255), (600, 320), (510, 320)]),
     ("torso", [(210, 250), (480, 250), (485, 510), (210, 510)])] +
    _leg_claims(215, 485, 495),
    [dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
          joints=[(272, 292), (255, 385), (345, 442), (392, 452)], radii=[40, 30]),
     dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
          joints=[(438, 272), (505, 285), (545, 282), (572, 285)], radii=[40, 30])] +
    _legs((300, 505), (425, 505)),
    dict(_GS_TREE), {"root": (355, 490), "torso": (355, 490), "head": (330, 252),
                     "tie": (330, 300)},
    {"strum": {"forearm_R": -14, "head": 2}, "bob": {"head": 3, "torso": 2},
     "step": {"thigh_R": 10, "thigh_L": -10, "shin_R": -8, "shin_L": 8}},
    ["CANDIDATE card - approval is Ryan's call; rig built ready.",
     "The red guitar is a PROP (excluded); body behind it completed. "
     "Grip: hand_L on the neck, hand_R strums at the body."],
    ["torso"], reach=200)
SPECS["gsguitar"]["exclude"] = [[(285, 355), (625, 215), (645, 268),
                                 (485, 545), (295, 545)]]

# ---- Gold Stars DRUMS (red rooster at a kit; kit = scenery prop) ----
_gs("gsdrums", "Gold Stars - Drums", "gsdrums.png",
    "art/goldstars-drums-card-v2-CANDIDATE.webp (CANDIDATE card)",
    (360, 430),
    [("head", [(270, 15), (490, 15), (490, 270), (270, 270)]),
     ("tail", [(55, 255), (285, 255), (285, 490), (55, 490)]),
     ("upperarm_R", [(255, 270), (350, 270), (345, 360), (250, 360)]),
     ("forearm_R", [(245, 340), (350, 340), (355, 420), (250, 420)]),
     ("hand_R", [(255, 395), (360, 395), (360, 460), (260, 460)]),
     ("upperarm_L", [(420, 270), (530, 270), (535, 350), (425, 350)]),
     ("forearm_L", [(470, 260), (580, 260), (585, 340), (475, 340)]),
     ("hand_L", [(505, 270), (600, 270), (600, 335), (510, 335)]),
     ("torso", [(255, 260), (500, 260), (505, 520), (255, 520)])],
    [dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
          joints=[(300, 290), (272, 352), (292, 415), (308, 445)], radii=[38, 30]),
     dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
          joints=[(462, 288), (512, 292), (540, 295), (562, 298)], radii=[38, 30])],
    {"tail": ("root", 2), "torso": ("root", 10),
     "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
     "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
     "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
     "head": ("torso", 30)},
    {"root": (360, 430), "torso": (360, 430), "head": (375, 262),
     "tail": (270, 300)},
    {"hit_R": {"forearm_R": 22, "head": 2}, "hit_L": {"forearm_L": -22, "head": 2},
     "bounce": {"torso": 2, "head": 3, "__dy": -4}},
    ["CANDIDATE card - approval is Ryan's call; rig built ready.",
     "The drum KIT is scenery (excluded). His LEGS are behind the kit "
     "in the card and are NOT built (no leg art exists in the open; "
     "he performs seated at the kit, so the rig is upper-body by "
     "design of the source). Drumsticks ride the "
     "hand parts. This is the chicken-skeleton drummer per RIG-PLAN."],
    ["torso"], reach=160)
SPECS["gsdrums"]["exclude"] = [[(375, 295), (660, 295), (660, 720), (375, 720)]]

# ---- Gold Stars SAX (cream ram; sax = prop) ----
_gs("gssax", "Gold Stars - Sax", "gssax.png",
    "art/goldstars-sax-card-v1-CANDIDATE.webp (CANDIDATE card)",
    (355, 480),
    [("head", [(155, 15), (530, 15), (530, 290), (155, 290)]),
     ("tie", [(300, 270), (350, 270), (350, 430), (300, 430)], "black"),
     ("upperarm_R", [(190, 290), (310, 290), (305, 420), (185, 420)]),
     ("forearm_R", [(260, 380), (400, 380), (405, 480), (265, 480)]),
     ("hand_R", [(330, 420), (440, 420), (440, 500), (335, 500)]),
     ("upperarm_L", [(390, 290), (520, 290), (525, 420), (395, 420)]),
     ("forearm_L", [(380, 370), (520, 370), (525, 470), (385, 470)]),
     ("hand_L", [(400, 400), (510, 400), (510, 490), (405, 490)]),
     ("torso", [(200, 280), (510, 280), (515, 540), (200, 540)])] +
    _leg_claims(215, 490, 525),
    [dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
          joints=[(272, 315), (262, 408), (345, 452), (392, 462)], radii=[40, 30]),
     dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
          joints=[(448, 315), (462, 402), (448, 445), (442, 462)], radii=[40, 30])] +
    _legs((305, 535), (425, 535)),
    dict(_GS_TREE), {"root": (355, 480), "torso": (355, 480), "head": (340, 282),
                     "tie": (340, 330)},
    {"sway": {"torso": 2, "head": -2, "forearm_R": 8, "forearm_L": -8},
     "bob": {"head": 3, "torso": 2},
     "step": {"thigh_R": 10, "thigh_L": -10, "shin_R": -8, "shin_L": 8}},
    ["CANDIDATE card - approval is Ryan's call; rig built ready.",
     "The saxophone is a PROP (excluded); his hands grip it inside the "
     "excluded zone, so the hand parts end at the instrument's edge - "
     "in layout the sax parents across both hands. Body behind the "
     "sax is completed and flagged. Ram skeleton unit 1 of 3. "
     "thigh_L is PARTIAL - its upper outer section is behind the sax "
     "in the card; flagged, not invented."],
    ["torso"], reach=200)
SPECS["gssax"]["exclude"] = [[(362, 318), (562, 318), (562, 642), (402, 642), (362, 520)]]

# ---- Gold Stars TROMBONE (grey ram; trombone = prop) ----
_gs("gstbone", "Gold Stars - Trombone", "gstbone.png",
    "art/goldstars-trombone-card-v2-CANDIDATE.webp (CANDIDATE card)",
    (350, 480),
    [("head", [(105, 15), (440, 15), (440, 300), (105, 300)]),
     ("tie", [(255, 280), (305, 280), (305, 440), (255, 440)], "black"),
     ("upperarm_R", [(150, 300), (280, 300), (275, 430), (145, 430)]),
     ("forearm_R", [(230, 340), (390, 340), (395, 430), (235, 430)]),
     ("hand_R", [(320, 350), (430, 350), (430, 430), (325, 430)]),
     ("upperarm_L", [(330, 300), (470, 300), (475, 420), (335, 420)]),
     ("forearm_L", [(350, 330), (490, 330), (495, 420), (355, 420)]),
     ("hand_L", [(385, 345), (490, 345), (490, 425), (390, 425)]),
     ("torso", [(160, 290), (470, 290), (475, 540), (160, 540)])] +
    _leg_claims(175, 460, 525),
    [dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
          joints=[(245, 325), (238, 415), (322, 385), (368, 388)], radii=[40, 30]),
     dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
          joints=[(408, 322), (425, 385), (428, 392), (430, 398)], radii=[40, 30])] +
    _legs((275, 535), (395, 535)),
    dict(_GS_TREE), {"root": (350, 480), "torso": (350, 480), "head": (290, 292),
                     "tie": (290, 340)},
    {"slide": {"forearm_L": -10, "head": 2}, "bob": {"head": 3, "torso": 2},
     "step": {"thigh_R": 10, "thigh_L": -10, "shin_R": -8, "shin_L": 8}},
    ["CANDIDATE card - approval is Ryan's call; rig built ready.",
     "The trombone is a PROP (excluded) - its slide is a moving prop "
     "part in layout; the rig's left hand grips the slide brace point. "
     "Ram skeleton unit 2 of 3."],
    ["torso"], reach=200)
SPECS["gstbone"]["exclude"] = [[(355, 275), (645, 355), (645, 545), (555, 565),
                                (355, 425)]]

# ---- Gold Stars TRUMPET (black ram; trumpet = prop) ----
_gs("gstpt", "Gold Stars - Trumpet", "gstpt.png",
    "art/goldstars-trumpet-card-v1-CANDIDATE.webp (CANDIDATE card)",
    (350, 470),
    [("head", [(95, 15), (450, 15), (450, 290), (95, 290)]),
     ("tie", [(240, 280), (290, 280), (290, 440), (240, 440)], "black"),
     ("upperarm_R", [(165, 290), (290, 290), (285, 420), (160, 420)]),
     ("forearm_R", [(270, 320), (430, 320), (435, 410), (275, 410)]),
     ("hand_R", [(360, 320), (480, 320), (480, 405), (365, 405)]),
     ("upperarm_L", [(330, 290), (470, 290), (475, 400), (335, 400)]),
     ("forearm_L", [(360, 300), (510, 300), (515, 390), (365, 390)]),
     ("hand_L", [(420, 300), (530, 300), (530, 385), (425, 385)]),
     ("torso", [(175, 280), (460, 280), (465, 530), (175, 530)])] +
    _leg_claims(185, 450, 515),
    [dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
          joints=[(255, 318), (252, 405), (365, 362), (415, 362)], radii=[40, 30]),
     dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
          joints=[(405, 315), (445, 345), (462, 342), (478, 342)], radii=[40, 30])] +
    _legs((270, 525), (385, 525)),
    dict(_GS_TREE), {"root": (350, 470), "torso": (350, 470), "head": (280, 282),
                     "tie": (280, 330)},
    {"play": {"forearm_R": 6, "forearm_L": -6, "head": -2},
     "bob": {"head": 3, "torso": 2},
     "step": {"thigh_R": 10, "thigh_L": -10, "shin_R": -8, "shin_L": 8}},
    ["CANDIDATE card - approval is Ryan's call; rig built ready.",
     "The trumpet is a PROP (excluded); both hands grip at the valve "
     "cluster. Ram skeleton unit 3 of 3."],
    ["torso"], reach=200)
SPECS["gstpt"]["exclude"] = [[(395, 275), (625, 275), (625, 425), (395, 425)]]

# ---------------- CHICO (rooster rig unit; boxing gloves = hands) -------------
SPECS["chico"] = dict(
    name="chico", display="Chico (rooster rig)", sprite="chico.png",
    source="art/chico-card-v1.webp (approved solo card)",
    root=(390, 520),
    claims=[
        ("comb", [(330, 15), (460, 15), (460, 110), (330, 110)], "red"),
        ("head", [(290, 60), (550, 60), (550, 300), (290, 300)]),
        ("tail", [(95, 290), (300, 290), (300, 480), (95, 480)]),
        ("upperarm_R", [(205, 300), (330, 300), (325, 430), (208, 430)]),
        ("forearm_R", [(200, 415), (325, 415), (320, 520), (202, 520)]),
        ("hand_R", [(205, 420), (290, 420), (290, 530), (208, 530)]),
        ("upperarm_L", [(470, 300), (620, 300), (620, 430), (475, 430)]),
        ("forearm_L", [(475, 415), (620, 415), (618, 520), (480, 520)]),
        ("hand_L", [(500, 415), (620, 415), (618, 525), (505, 525)]),
        ("tank", [(305, 290), (510, 290), (510, 480), (305, 480)], "cream_loose"),
        ("shorts", [(285, 460), (520, 460), (520, 560), (285, 560)], "red"),
        ("torso", [(290, 285), (520, 285), (520, 545), (290, 545)]),
        ("thigh_R", [(290, 535), (400, 535), (395, 625), (295, 625)]),
        ("shin_R", [(295, 612), (395, 612), (390, 720), (300, 720)]),
        ("thigh_L", [(400, 535), (515, 535), (520, 625), (405, 625)]),
        ("shin_L", [(405, 612), (520, 612), (525, 720), (410, 720)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(312, 322), (225, 418), (222, 472), (224, 505)], radii=[46, 38]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(492, 322), (548, 415), (552, 465), (555, 495)], radii=[46, 38]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(345, 548), (342, 620), (338, 688)], radii=[36]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(458, 548), (462, 620), (468, 688)], radii=[36]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "tank"]},
    completion_into="torso", fill_reach=160,
    body_parts=["torso", "tank", "shorts", "head", "thigh_R", "thigh_L"],
    tree={"tail": ("root", 2), "torso": ("root", 10), "tank": ("torso", 12),
          "shorts": ("torso", 11), "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
          "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
          "head": ("torso", 30), "comb": ("head", 33)},
    pivots={"root": (390, 520), "torso": (390, 520), "tank": (390, 520),
            "shorts": (390, 520), "tail": (285, 330), "head": (400, 292),
            "comb": (400, 292)},
    grips={"hand_R": (222, 478), "hand_L": (552, 470)},
    test_poses={"jab_R": {"upperarm_R": -18, "forearm_R": 55, "hand_R": 10},
                "guard": {"forearm_R": 70, "forearm_L": -70, "head": 3},
                "crouch": dict(CROUCH)},
    notes=["THE rooster skeleton: all roosters build on Chico's design "
           "(canon). His hands are BOXING GLOVES (hand parts include "
           "the gloves). Tail feathers are one part on the back."],
)

# ---------------- CHEY (hen rig unit; arms CROSSED) ----------------------------
SPECS["chey"] = dict(
    name="chey", display="Chey (hen rig)", sprite="chey.png",
    source="art/chey-card-v1.webp (approved solo card)",
    root=(380, 520),
    claims=[
        ("comb", [(355, 15), (445, 15), (445, 95), (355, 95)], "black"),
        ("head", [(300, 60), (540, 60), (540, 300), (300, 300)]),
        ("tail", [(120, 330), (300, 330), (300, 520), (120, 520)]),
        ("upperarm_R", [(270, 290), (390, 290), (390, 410), (270, 410)]),
        ("forearm_R", [(265, 350), (520, 350), (525, 435), (270, 435)]),
        ("hand_R", [(455, 355), (560, 355), (560, 435), (460, 435)]),
        ("upperarm_L", [(420, 290), (545, 290), (545, 410), (425, 410)]),
        ("forearm_L", [(255, 365), (510, 365), (515, 450), (260, 450)]),
        ("hand_L", [(245, 370), (350, 370), (350, 450), (250, 450)]),
        ("shirt", [(285, 300), (520, 300), (520, 500), (285, 500)], "red"),
        ("torso", [(275, 290), (530, 290), (530, 530), (275, 530)]),
        ("thigh_R", [(290, 510), (400, 510), (395, 605), (295, 605)]),
        ("shin_R", [(295, 592), (395, 592), (390, 720), (300, 720)]),
        ("thigh_L", [(400, 510), (510, 510), (515, 605), (405, 605)]),
        ("shin_L", [(405, 592), (515, 592), (520, 720), (410, 720)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(322, 315), (345, 372), (462, 392), (502, 395)], radii=[40, 32]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(478, 315), (452, 378), (338, 405), (298, 408)], radii=[40, 32]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(345, 522), (342, 600), (338, 685)], radii=[36]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(455, 522), (458, 600), (464, 685)], radii=[36]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "shirt"]},
    completion_into="torso", fill_reach=220,
    body_parts=["torso", "shirt", "head", "thigh_R", "thigh_L"],
    tree={"tail": ("root", 2), "torso": ("root", 10), "shirt": ("torso", 11),
          "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 24), "upperarm_L": ("torso", 18),
          "forearm_L": ("upperarm_L", 19), "hand_L": ("forearm_L", 23),
          "head": ("torso", 30), "comb": ("head", 33)},
    pivots={"root": (380, 520), "torso": (380, 520), "shirt": (380, 520),
            "tail": (285, 360), "head": (405, 292), "comb": (405, 292)},
    test_poses={"sway": {"forearm_R": 15, "forearm_L": -15, "head": 3},
                "uncross_R": {"upperarm_R": -25, "forearm_R": 40},
                "uncross_L": {"upperarm_L": 25, "forearm_L": -40},
                "crouch": dict(CROUCH)},
    notes=["THE hen skeleton: all hens build on Chey's design (canon). "
           "REST POSE IS ARMS-CROSSED (R chain over L, z 20-24 over "
           "18-23 - see layer manifest)."],
)

# ---------------- HONU (human; arms CROSSED) ----------------------------------
SPECS["honu"] = dict(
    name="honu", display="Honu", sprite="honu.png",
    source="art/honu-concept-v2.webp (approved solo card)",
    root=(360, 480),
    claims=[
        ("head", [(245, 15), (455, 15), (455, 230), (245, 230)]),
        ("upperarm_R", [(265, 235), (350, 235), (350, 350), (265, 350)]),
        ("forearm_R", [(270, 290), (465, 290), (470, 360), (275, 360)]),
        ("hand_R", [(410, 295), (485, 295), (485, 360), (415, 360)]),
        ("upperarm_L", [(355, 235), (455, 235), (455, 350), (360, 350)]),
        ("forearm_L", [(255, 305), (450, 305), (455, 375), (260, 375)]),
        ("hand_L", [(245, 310), (330, 310), (330, 375), (250, 375)]),
        ("top", [(260, 225), (455, 225), (455, 430), (260, 430)], "black"),
        ("shorts", [(265, 415), (455, 415), (455, 545), (265, 545)], "black"),
        ("torso", [(255, 220), (460, 220), (460, 500), (255, 500)]),
        ("thigh_R", [(272, 500), (358, 500), (352, 600), (278, 600)]),
        ("shin_R", [(278, 585), (352, 585), (346, 720), (272, 720)]),
        ("thigh_L", [(358, 500), (448, 500), (452, 600), (364, 600)]),
        ("shin_L", [(364, 585), (452, 585), (458, 720), (370, 720)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(305, 258), (330, 305), (425, 322), (455, 328)], radii=[36, 28]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(408, 258), (385, 312), (295, 338), (268, 342)], radii=[36, 28]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(315, 512), (310, 592), (302, 678)], radii=[34]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(405, 512), (408, 592), (414, 678)], radii=[34]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "top"], "px": 10},
    completion_into="torso", fill_reach=200,
    body_parts=["torso", "top", "shorts", "head", "thigh_R", "thigh_L"],
    tree={"torso": ("root", 10), "top": ("torso", 12), "shorts": ("torso", 11),
          "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 24), "upperarm_L": ("torso", 18),
          "forearm_L": ("upperarm_L", 19), "hand_L": ("forearm_L", 23),
          "head": ("torso", 30)},
    pivots={"root": (360, 480), "torso": (360, 480), "top": (360, 480),
            "shorts": (360, 480), "head": (352, 224)},
    test_poses={"sway": {"forearm_R": 15, "forearm_L": -15, "head": 3},
                "uncross_R": {"upperarm_R": -25, "forearm_R": 40},
                "uncross_L": {"upperarm_L": 25, "forearm_L": -40},
                "crouch": dict(CROUCH)},
    notes=["Human rig. REST POSE IS ARMS-CROSSED (R over L at the chest "
           "- see layer manifest). Hair bun rides the head part."],
)

# ---------------- UNKA RHAMEN (human; arms at sides) ---------------------------
SPECS["unka"] = dict(
    name="unka", display="Unka Rhamen", sprite="unka.png",
    source="art/unka-rhamen-concept-v2.webp (approved solo card)",
    root=(360, 490),
    claims=[
        ("head", [(245, 15), (470, 15), (470, 245), (245, 245)]),
        ("upperarm_R", [(195, 250), (300, 250), (295, 400), (190, 400)]),
        ("forearm_R", [(185, 385), (295, 385), (290, 520), (190, 520)]),
        ("hand_R", [(190, 500), (290, 500), (288, 575), (195, 575)]),
        ("upperarm_L", [(415, 250), (525, 250), (530, 400), (420, 400)]),
        ("forearm_L", [(420, 385), (530, 385), (528, 520), (425, 520)]),
        ("hand_L", [(425, 500), (528, 500), (525, 575), (430, 575)]),
        ("tank", [(270, 240), (460, 240), (460, 445), (270, 445)], "black"),
        ("belt", [(265, 435), (465, 435), (465, 475), (265, 475)], "brown"),
        ("shorts", [(260, 465), (470, 465), (470, 565), (260, 565)], "black"),
        ("torso", [(255, 235), (465, 235), (465, 520), (255, 520)]),
        ("thigh_R", [(268, 545), (360, 545), (355, 630), (272, 630)]),
        ("shin_R", [(272, 618), (355, 618), (350, 720), (275, 720)]),
        ("thigh_L", [(360, 545), (455, 545), (460, 630), (365, 630)]),
        ("shin_L", [(365, 618), (460, 618), (465, 720), (370, 720)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(272, 275), (228, 392), (224, 508), (228, 552)], radii=[42, 34]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(442, 275), (488, 392), (492, 508), (488, 552)], radii=[42, 34]),
        dict(name="leg_R", parts=["thigh_R", "shin_R"],
             joints=[(314, 556), (310, 624), (304, 686)], radii=[36]),
        dict(name="leg_L", parts=["thigh_L", "shin_L"],
             joints=[(408, 556), (412, 624), (418, 686)], radii=[36]),
    ],
    neck_skirt={"head": "head", "under": ["torso", "tank"], "px": 12},
    completion_into="torso", fill_reach=25,
    body_parts=["torso", "tank", "shorts", "head", "thigh_R", "thigh_L"],
    tree={"torso": ("root", 10), "tank": ("torso", 12), "belt": ("torso", 13),
          "shorts": ("torso", 11), "thigh_R": ("root", 5), "thigh_L": ("root", 5),
          "shin_R": ("thigh_R", 6), "shin_L": ("thigh_L", 6),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 22), "upperarm_L": ("torso", 20),
          "forearm_L": ("upperarm_L", 21), "hand_L": ("forearm_L", 22),
          "head": ("torso", 30)},
    pivots={"root": (360, 490), "torso": (360, 490), "tank": (360, 490),
            "belt": (360, 490), "shorts": (360, 490), "head": (355, 238)},
    test_poses=biped_poses(),
    notes=["Human rig; belt is its own part over the shorts. Grey-streak "
           "hair and bun ride the head part."],
)

# ---------------- JACKSON (chameleon; card CROPPED at the wrap) ----------------
SPECS["jackson"] = dict(
    name="jackson", display="Jackson", sprite="jackson.png",
    source="art/jackson-chameleon-unnamed.jpg (solo card, CROPPED at the wrap)",
    root=(360, 500),
    claims=[
        ("head", [(270, 15), (620, 15), (620, 330), (270, 330)]),
        ("tail", [(100, 480), (290, 480), (290, 700), (100, 700)]),
        ("upperarm_R", [(270, 330), (390, 330), (390, 450), (270, 450)]),
        ("forearm_R", [(280, 390), (500, 390), (505, 470), (285, 470)]),
        ("hand_R", [(430, 395), (540, 395), (540, 470), (435, 470)]),
        ("upperarm_L", [(390, 330), (520, 330), (520, 450), (395, 450)]),
        ("forearm_L", [(270, 405), (480, 405), (485, 485), (275, 485)]),
        ("hand_L", [(255, 410), (360, 410), (360, 485), (260, 485)]),
        ("wrap", [(250, 560), (560, 560), (560, 720), (250, 720)], "cream_loose"),
        ("torso", [(255, 320), (560, 320), (560, 600), (255, 600)]),
    ],
    chains=[
        dict(name="arm_R", parts=["upperarm_R", "forearm_R", "hand_R"],
             joints=[(318, 355), (345, 415), (448, 432), (485, 435)], radii=[38, 30]),
        dict(name="arm_L", parts=["upperarm_L", "forearm_L", "hand_L"],
             joints=[(462, 355), (432, 422), (325, 445), (288, 448)], radii=[38, 30]),
    ],
    neck_skirt={"head": "head", "under": ["torso"], "px": 16},
    completion_into="torso", fill_reach=220,
    body_parts=["torso", "wrap", "head"],
    tree={"tail": ("root", 2), "torso": ("root", 10), "wrap": ("torso", 11),
          "upperarm_R": ("torso", 20), "forearm_R": ("upperarm_R", 21),
          "hand_R": ("forearm_R", 24), "upperarm_L": ("torso", 18),
          "forearm_L": ("upperarm_L", 19), "hand_L": ("forearm_L", 23),
          "head": ("torso", 30)},
    pivots={"root": (360, 500), "torso": (360, 500), "wrap": (360, 500),
            "tail": (270, 520), "head": (400, 322)},
    test_poses={"sway": {"forearm_R": 15, "forearm_L": -15, "head": 3},
                "uncross_R": {"upperarm_R": -25, "forearm_R": 40},
                "uncross_L": {"upperarm_L": 25, "forearm_L": -40},
                "tail_sway": {"tail": 10, "head": -3}},
    notes=["PARTIAL BY SOURCE: the card is cropped at the wrap - no leg "
           "art exists below it. The rig is head/torso/crossed arms/"
           "curled tail; legs cannot be built or gated until a "
           "full-body card exists. Do NOT invent legs.",
           "REST POSE IS ARMS-CROSSED (R over L - see layer manifest). "
           "His casque horns ride the head part."],
)


# Gold Stars: instruments are PROP PARTS (claimed whole, parented to
# the torso above the body but below the gripping hands); the body
# behind each prop is completed via complete_parts. This replaces the
# exclusion approach - a fused held prop is the honest treatment for
# a card that only exists in the holding pose.
for _n in ("gsbass", "gsguitar", "gsdrums", "gssax", "gstbone", "gstpt"):
    _s = SPECS[_n]
    for _poly in _s.pop("exclude", []):
        _s["claims"].append(("prop", _poly, None, "first"))
    _s["tree"]["prop"] = ("torso", 15)
    _s["pivots"]["prop"] = _s["root"]
    _s["complete_parts"] = ["prop"]
    _s["notes"].append("The instrument is a PROP PART (own layer, "
                       "z 15: above the torso, below the gripping "
                       "hands); it can be hidden/replaced in layout "
                       "without touching the character.")
# REST_ORDERS (literal layer-contract data) begins here; the full
# LAYER CONTRACT section — helpers, crossing declarations, prop
# parenting, accessory rules and Zero's manifest — follows it.
REST_ORDERS = {
    'dig': ['thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'head', 'crest'],
    'brine': ['torso', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'head', 'beak_upper', 'beak_lower'],
    'paka': ['tail', 'thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'lei', 'head', 'flower'],
    'ronrico': ['tail', 'thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'monitor', 'torso', 'shirt', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'head', 'eyepatch'],
    'mona': ['tail', 'thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'shorts', 'top', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'head', 'flower'],
    'ika': ['tail', 'thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'belly', 'shirt', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'head', 'scrunchie'],
    'yni': ['tail', 'thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'shirt', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'head'],
    'manx': ['thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'muumuu', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'head'],
    'cat': ['tail', 'thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'shorts', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'head'],
    'erv': ['thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'shorts', 'tank', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'head'],
    'harmony': ['thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'tank', 'upperarm_L', 'forearm_L', 'upperarm_R', 'forearm_R', 'hand_L', 'hand_R', 'head'],
    'charley': ['fin_dorsal', 'tail_fin', 'body_lower', 'body_upper', 'fin_pec_R', 'fin_pec_L', 'head', 'hat'],
    'johnny': ['tail', 'thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'wing_R', 'head', 'pompadour'],
    'iau': ['tail', 'thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'necklace', 'head'],
    'block': ['thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'tank', 'upperarm_L', 'forearm_L', 'upperarm_R', 'forearm_R', 'hand_L', 'hand_R', 'head'],
    'tackle': ['tail', 'thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'tank', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'head'],
    'lulu': ['tail', 'thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'shirt', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'head'],
    'alton': ['thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'tie', 'head', 'horns', 'hat'],
    'gsbass': ['thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'prop', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'tie', 'head'],
    'gsguitar': ['thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'prop', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'tie', 'head'],
    'gsdrums': ['tail', 'torso', 'prop', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'head'],
    'gssax': ['thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'tie', 'head', 'prop'],
    'gstbone': ['thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'tie', 'head', 'prop', 'prop_slide'],
    'gstpt': ['thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'tie', 'head', 'prop'],
    'chico': ['tail', 'thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'shorts', 'tank', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'head', 'comb'],
    'chey': ['tail', 'thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'shirt', 'upperarm_L', 'forearm_L', 'upperarm_R', 'forearm_R', 'hand_L', 'hand_R', 'head', 'comb'],
    'honu': ['thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'shorts', 'top', 'upperarm_L', 'forearm_L', 'upperarm_R', 'forearm_R', 'hand_L', 'hand_R', 'head'],
    'unka': ['thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'torso', 'shorts', 'tank', 'belt', 'upperarm_R', 'upperarm_L', 'forearm_R', 'forearm_L', 'hand_R', 'hand_L', 'head'],
    'jackson': ['tail', 'torso', 'wrap', 'upperarm_L', 'forearm_L', 'upperarm_R', 'forearm_R', 'hand_L', 'hand_R', 'head'],
}


# ================= LAYER CONTRACT (Claude audit fixes, 2026-12-28) ============
# The layer manifest is a CONTRACT, not documentation (audit blockers
# B1/B2/B6/B7): the orders below are literal data in this schema file.
# rigbuild.py renders FROM rest_order and emits it as the rig's
# layer_manifest; render_rig_v2 / export_psd read the emitted manifest.
# Pose-state stacks are structured data (z_order lists), never prose.
#
# REST_ORDERS: the rest stack of every rig, back -> front. Derived
# from the approved rest frames, with two audit corrections applied:
# torso-parented accessories (lei, necklace, ties) sit BELOW the head
# (B10), and the sax/trumpet/trombone props sit at the FRONT so their
# mouthpieces stay visible at the head (B9).

def _crossed_order(rest):
    """Crossed-arm stack (house pattern, from the crossed-rest rigs):
    the arm chains interleave with the R chain above the L chain —
    forearm_R over forearm_L, hand_R over hand_L."""
    arms = [a for a in ("upperarm_L", "forearm_L", "upperarm_R",
                        "forearm_R", "hand_L", "hand_R") if a in rest]
    if len(arms) < 4:
        return list(rest)
    first = min(rest.index(a) for a in arms)
    others = [p for p in rest if p not in arms]
    return others[:first] + arms + others[first:]

_CROSS_POSES = {"fold", "guard"}
_CROSSED_REST = {"harmony", "block", "chey", "honu", "jackson"}

def _pose_overrides(name, spec):
    """Structured, machine-readable pose stacks for every test pose."""
    rest = REST_ORDERS[name]
    out = {}
    for pose in spec.get("test_poses", {}):
        if pose in _CROSS_POSES:
            out[pose] = {
                "kind": "z_order_override",
                "z_order_back_to_front": _crossed_order(rest),
                "crossing": {"on_top_chain": "R",
                             "detail": "crossed-arm stack: R chain "
                                       "interleaved above L (forearm_R "
                                       "over forearm_L, hand_R over "
                                       "hand_L)"},
                "angles": f"test_poses[{pose!r}]"}
        elif pose in ("uncross_R", "uncross_L") and name in _CROSSED_REST:
            out[pose] = {
                "kind": "z_order_override",
                "z_order_back_to_front": list(rest),
                "crossing": {"on_top_chain": "R",
                             "detail": "the rest stack IS the crossed "
                                       "stack (R chain over L at the "
                                       "chest); hand_L sits above "
                                       "forearm_R at the far side, as "
                                       "drawn in the card"},
                "angles": f"test_poses[{pose!r}]"}
        else:
            out[pose] = {
                "kind": "z_order_override",
                "z_order_back_to_front": list(rest),
                "crossing": None,
                "angles": f"test_poses[{pose!r}]"}
    return out

# Torso-parented accessories: below the head by declaration (B10) —
# they can never paint over chin or face. (Head-parented accessories —
# flowers, combs, hats, eyepatch, scrunchie — ride the head and are
# not in this class.)
ACCESSORY_BELOW_HEAD = {
    "paka": ["lei"], "iau": ["necklace"], "alton": ["tie"],
    "gsbass": ["tie"], "gsguitar": ["tie"], "gssax": ["tie"],
    "gstbone": ["tie"], "gstpt": ["tie"],
}
for _n, _accs in ACCESSORY_BELOW_HEAD.items():
    for _a in _accs:
        _par, _z = SPECS[_n]["tree"][_a]
        SPECS[_n]["tree"][_a] = (_par, 25)  # band below head (30)

# Instrument parenting (B9): a held instrument follows the hand(s)
# its spec notes name — it is no longer parented to the torso.
# gsdrums is the declared exception: its prop part is the drum KIT
# (scenery); the drumsticks ride the hand parts, per its spec note.
PROP_PARENTING = {
    "gsbass": {"prop": {
        "parent": "hand_L", "follows": ["hand_L"],
        "grip_hands": ["hand_R", "hand_L"],
        "note": "spec note: 'the prop parents to hand_L in layout' — "
                "hand_R on the neck, hand_L at the body"}},
    "gsguitar": {"prop": {
        "parent": "hand_L", "follows": ["hand_L"],
        "grip_hands": ["hand_L", "hand_R"],
        "note": "hand_L on the neck (the position-defining hand); "
                "hand_R strums at the body"}},
    "gsdrums": {"prop": {
        "parent": "torso", "role": "scenery", "follows": [],
        "grip_hands": [],
        "note": "the prop part is the drum KIT — scenery the drummer "
                "sits at; it follows no hand. Drumsticks ride the "
                "hand parts (spec note)."}},
    "gssax": {"prop": {
        "parent": "hand_R", "follows": ["hand_R", "hand_L"],
        "grip_hands": ["hand_R", "hand_L"],
        "note": "spec note: 'the sax parents across both hands' — "
                "primary parent hand_R, also follows hand_L. "
                "Front-most layer: mouthpiece stays visible at the "
                "head (B9)."}},
    "gstbone": {
        "prop": {
            "parent": "hand_R", "follows": ["hand_R"],
            "grip_hands": ["hand_R"],
            "note": "bell/body section, held at the grip by hand_R. "
                    "Front-most layer: mouthpiece visible at the "
                    "head (B9)."},
        "prop_slide": {
            "parent": "hand_L", "follows": ["hand_L"],
            "grip_hands": ["hand_L"],
            "note": "the moving slide — its own part (split from prop "
                    "by split_gstbone_slide.py). Spec note: 'the "
                    "rig's left hand grips the slide brace point.' "
                    "Drawn above prop: the outer slide wraps the "
                    "body's inner tubes."}},
    "gstpt": {"prop": {
        "parent": "hand_R", "follows": ["hand_R", "hand_L"],
        "grip_hands": ["hand_R", "hand_L"],
        "note": "both hands grip at the valve cluster; primary "
                "parent hand_R. Front-most layer: mouthpiece stays "
                "visible at the head (B9)."}},
}

def _chain_pivot(spec, part):
    """Pivot rigbuild would assign `part`: spec pivots, else the
    chain joint at the part's index in its chain."""
    if part in spec.get("pivots", {}):
        return spec["pivots"][part]
    for ch in spec.get("chains", []):
        if part in ch["parts"]:
            return ch["joints"][ch["parts"].index(part)]
    return spec["root"]

for _n, _props in PROP_PARENTING.items():
    for _p, _info in _props.items():
        if _p in SPECS[_n]["tree"]:
            _par, _z = SPECS[_n]["tree"][_p]
            SPECS[_n]["tree"][_p] = (_info["parent"], _z)
            SPECS[_n]["pivots"][_p] = _chain_pivot(SPECS[_n],
                                                   _info["parent"])
SPECS["gstbone"]["post_build_parts"] = ["prop_slide"]

for _n, _s in SPECS.items():
    _s["rest_order"] = REST_ORDERS[_n]
    _s["pose_overrides"] = _pose_overrides(_n, _s)
    _s["accessory_below_head"] = ACCESSORY_BELOW_HEAD.get(_n, [])
    _s["prop_parenting"] = PROP_PARENTING.get(_n, {})

# ---------------- ZERO (shared schema; built by build_zero_rig_v2.py) --------
# Zero is built by his own builder, but his layer contract lives here
# with the rest of the schema: a rebuild emits THIS manifest, so it
# can never silently drop it again (B6).
ZERO_REST_ORDER = [
    "tail", "thigh_L", "shin_L", "foot_L", "torso",
    "upperarm_L", "forearm_L", "hand_L",
    "thigh_R", "shin_R", "foot_R",
    "upperarm_R", "forearm_R", "hand_R",
    "shirt", "necklace", "crest", "head", "beak",
]
ZERO_POSE_OVERRIDES = {
    "T1-01 grip": {
        "kind": "z_order_override",
        "z_order_back_to_front": [
            "tail", "thigh_L", "shin_L", "foot_L", "torso",
            "upperarm_L", "upperarm_R", "thigh_R", "shin_R", "foot_R",
            "shirt", "necklace", "prop:page",
            "forearm_R", "forearm_L", "hand_R", "hand_L",
            "crest", "head", "beak",
        ],
        "crossing": None,
        "props": {"prop:page": {
            "source": "bible/props/crossword-pack/CROSSWORD-SHEET.webp",
            "parented_to": ["hand_R", "hand_L"],
            "transform": "solved from the hands' grip points by "
                         "pose_zero_grip.py — the page follows the "
                         "hands by construction"}},
        "declared_moves_vs_rest": [
            "upperarm_R moves below the right leg (thigh_R/shin_R/foot_R)",
            "shirt and necklace move below both forearms and both hands",
            "the page (prop:page) sits above shirt/necklace and below "
            "the forearms — the forearms lie above the page's side "
            "edges, and both hands lie above the page",
            "hand_L moves from below the right leg to above the page",
        ],
        "angles": "solved by pose_zero_grip.py",
    },
}
# The T1-01 layout's full stack, declared as data (B3): three passes.
ZERO_LAYOUT_STACKS = {
    "T1-01": {
        "plate": "bible/backgrounds/hut-x-change-interior-v1.webp",
        "placement": {"scale": 0.57, "offset_xy": [1196, 380],
                      "mirror": True},
        "passes": [
            {"pass": 1, "type": "character", "pose": "T1-01 grip",
             "z_order_from": "layer_manifest.pose_overrides"
                             "['T1-01 grip'].z_order_back_to_front"},
            {"pass": 2, "type": "plate_restore", "region": "counter",
             "mask": {"kind": "counter_region",
                      "derived_from": "the plate only",
                      "method": "counter top edge per column: "
                                "strongest vertical gradient inside "
                                "the counter band, median-smoothed — "
                                "build_rigged_layout.counter_boundary"}},
            {"pass": 3, "type": "overpass", "pose": "T1-01 grip",
             "parts": ["prop:page", "forearm_R", "forearm_L",
                       "hand_R", "hand_L"],
             "masked_to": "the pass-2 counter region — the overpass "
                          "can only draw over the counter, never "
                          "above the counter top edge (never over "
                          "head, beak or crest)"},
        ],
    },
}
ZERO_LAYER_MANIFEST = {
    "rest_z_order_back_to_front": ZERO_REST_ORDER,
    "pose_overrides": ZERO_POSE_OVERRIDES,
    "layout_stacks": ZERO_LAYOUT_STACKS,
}
