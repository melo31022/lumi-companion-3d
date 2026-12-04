from lumi.character.controller import CharacterController


class FakePage:
    def __init__(self):
        self.scripts = []

    def runJavaScript(self, script):
        self.scripts.append(script)


class FakeWebView:
    def __init__(self):
        self.fake_page = FakePage()

    def page(self):
        return self.fake_page


def test_emotion_is_limited_to_supported_values():
    view = FakeWebView()
    controller = CharacterController(view)
    controller.set_emotion("not-an-emotion")
    assert '"neutral"' in view.fake_page.scripts[-1]


def test_talking_state_is_sent_to_view():
    view = FakeWebView()
    controller = CharacterController(view)
    controller.set_talking(True)
    assert "setTalking(true)" in view.fake_page.scripts[-1]


def test_missing_vrm_is_ignored(tmp_path):
    view = FakeWebView()
    controller = CharacterController(view)
    controller.load_vrm(tmp_path / "missing.vrm")
    assert view.fake_page.scripts == []


def test_imported_model_is_passed_to_view(tmp_path):
    model = tmp_path / "character.glb"
    model.write_bytes(b"model")
    view = FakeWebView()
    CharacterController(view).load_model(model)
    assert "loadModel(" in view.fake_page.scripts[-1]
    assert model.name in view.fake_page.scripts[-1]


def test_reset_clears_current_avatar():
    view = FakeWebView()
    CharacterController(view).reset_avatar()
    assert "resetAvatar()" in view.fake_page.scripts[-1]


def test_lip_sync_text_is_passed_safely_to_javascript():
    view = FakeWebView()
    CharacterController(view).set_lip_sync_text('Olá, "Lumi"!')
    assert "setLipSyncText(" in view.fake_page.scripts[-1]
    assert r'\"Lumi\"' in view.fake_page.scripts[-1]


def test_lip_sync_progress_is_clamped():
    view = FakeWebView()
    CharacterController(view).set_lip_sync_progress(1.5)
    assert "setLipSyncProgress(1.000000)" in view.fake_page.scripts[-1]



def test_behavior_command_is_serialized_and_sent_to_view():
    view = FakeWebView()
    CharacterController(view).apply_behavior({
        "gesture": "small_wave",
        "intensity": 0.75,
        "duration": 3,
    })
    script = view.fake_page.scripts[-1]
    assert "applyBehaviorCommand(" in script
    assert '"gesture":"small_wave"' in script


def test_invalid_behavior_is_sanitized_before_javascript():
    view = FakeWebView()
    CharacterController(view).apply_behavior({"gesture": "teleport", "intensity": 8})
    script = view.fake_page.scripts[-1]
    assert '"gesture":"none"' in script
    assert '"intensity":0' in script


def test_clear_behavior_sends_neutral_command():
    view = FakeWebView()
    CharacterController(view).clear_behavior()
    assert "applyBehaviorCommand(" in view.fake_page.scripts[-1]
