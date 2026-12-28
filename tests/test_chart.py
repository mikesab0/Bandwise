from bandwise.chart import band_labels

def test_pu_carbonyl_labels_go_on_separate_rows():
    # Michael's PU foam case: 1725 expected but missing, 1700 found at 1708.
    L = band_labels([(1725, "urethane C=O", False, None), (1700, "H-bonded C=O", True, 1708.0), (1530, "amide II", True, 1532.0)])
    by_x = {l["text"]: l for l in L}
    assert by_x["1708"]["row"] != by_x["1725"]["row"]
    assert by_x["1532"]["row"] == 0

def test_two_bands_found_at_one_peak_merge():
    L = band_labels([(1725, "urethane C=O", True, 1712.0), (1700, "H-bonded C=O", True, 1710.0)])
    assert len(L) == 1 and "urethane C=O" in L[0]["hover"] and "H-bonded C=O" in L[0]["hover"]

def test_hit_and_miss_never_merge():
    assert len(band_labels([(1000, "a", True, 1001.0), (1002, "b", False, None)])) == 2

def test_far_apart_labels_stay_on_one_row():
    assert {l["row"] for l in band_labels([(b, "x", True, float(b)) for b in (2920, 1450, 1376, 1168, 840)])} == {0}

def test_empty(): assert band_labels([]) == []
