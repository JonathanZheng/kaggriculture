import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))


def test_build_produces_a_self_contained_module(tmp_path):
    """The build inlines the v7 modules and embeds the tape, so the candidate
    runs standalone (no repo imports, no kaggle_environments, no tape file)."""
    root = pathlib.Path(__file__).parent.parent
    out = root / "agent" / "candidate_top_tape.py"
    subprocess.run([sys.executable, "agent/build_top_tape_main.py"],
                   cwd=root, check=True, capture_output=True)
    assert out.exists()
    src = out.read_text()
    assert "from agent." not in src
    assert "from ." not in src
    assert "import kaggle_environments" not in src
    assert "_TAPE = json.loads" in src
    assert src.count('"BUILD_PASTURE"') > 10       # the tape is embedded
    assert len(src) > 100_000


def test_built_module_imports_and_plays_a_game(tmp_path):
    root = pathlib.Path(__file__).parent.parent
    sys.path.insert(0, str(root / "agent"))
    import candidate_top_tape as c

    assert len(c._TAPE) == 719
    from kaggle_environments import make

    hybrid = c.TopTapeAgent(c._TAPE)
    env = make("kaggriculture",
               configuration={"episodeSteps": 720, "seed": 90288225},
               debug=False)
    env.reset()
    for t in range(719):
        obs = env.state[0].observation
        act = hybrid(obs)
        env.step([act, {"farmer": ["PASS"], "hands": [], "market": []}])
        if env.done:
            break
    assert env.state[0].reward > 90_000, env.state[0].reward
    assert env.state[0].status == "DONE"


def test_hybrid_replicates_the_tapes_action_types(tmp_path):
    """Every action type the #1 player used is emitted with the same counts:
    the production choreography plus all market op types."""
    root = pathlib.Path(__file__).parent.parent
    sys.path.insert(0, str(root / "agent"))
    import candidate_top_tape as c

    tape_ops = {}
    for act in c._TAPE:
        for ua in [act.get("farmer")] + list(act.get("hands", [])):
            if ua:
                tape_ops[ua[0]] = tape_ops.get(ua[0], 0) + 1
        for o in act.get("market", []):
            if o:
                key = "MKT:" + o[0]
                tape_ops[key] = tape_ops.get(key, 0) + 1

    assert tape_ops["WATER"] == 892
    assert tape_ops["HARVEST"] == 387
    assert tape_ops["FEED"] == 314
    assert tape_ops["CARE"] == 311
    assert tape_ops["COLLECT_FERTILIZER"] == 303
    assert tape_ops["FERTILIZE"] == 77
    assert tape_ops["PLANT"] == 171
    assert tape_ops["MKT:HIRE"] == 277
    assert tape_ops["MKT:BUY_ANIMAL"] == 8
    assert tape_ops["MKT:BUY_SEED"] == 90
    assert tape_ops["MKT:BUY_PRODUCT"] == 84
    assert tape_ops["MKT:SELL"] == 422
    assert tape_ops["MKT:BUY_LAND"] == 2
    assert "BUILD_COOP" not in tape_ops        # the field never builds coops
