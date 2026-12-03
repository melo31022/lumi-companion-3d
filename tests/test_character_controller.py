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
