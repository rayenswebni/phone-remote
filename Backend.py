import json
from pynput import keyboard, mouse


class backend:
    def __init__(self):
        self.mouse = mouse.Controller()
        self.keyboard = keyboard.Controller()
        self.pressed_keys = {}

    def action(self, message):
        payload = json.loads(message)
        if not isinstance(payload, dict):
            raise ValueError("WebSocket action must be a JSON object")

        action_type = payload.get("type")
        if action_type == "move":
            self.mouse.move(self._number(payload, "dx"), self._number(payload, "dy"))
        elif action_type == "click":
            self._click(payload.get("button"))
        elif action_type == "scroll":
            self.mouse.scroll(0, self._number(payload, "amount"))
        elif action_type == "text":
            text = payload.get("text")
            if not isinstance(text, str):
                raise ValueError("Text action must contain a string")
            self.keyboard.type(text)
        elif action_type == "key":
            self._key(payload.get("key"), payload.get("phase", "tap"))
        elif "button" in payload:
            self._click(payload["button"])
        else:
            raise ValueError("Unknown WebSocket action")

    @staticmethod
    def _number(payload, name):
        value = payload.get(name)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be a number")
        return int(value)

    def _click(self, button):
        mouse_button = {
            "left": mouse.Button.left,
            "right": mouse.Button.right,
        }.get(button)
        if mouse_button is None:
            raise ValueError("Unsupported mouse button")
        self.mouse.click(mouse_button)

    def _key(self, name, phase):
        key_names = {
            "volume_up": "media_volume_up",
            "volume_down": "media_volume_down",
            "volume_mute": "media_volume_mute",
        }
        key_name = key_names.get(name, name)
        key = getattr(keyboard.Key, key_name, None)
        if key is None:
            key = {
                "ctrl": keyboard.Key.ctrl,
                "alt": keyboard.Key.alt,
                "shift": keyboard.Key.shift,
                "space": keyboard.Key.space,
            }.get(name)
        if key is None:
            raise ValueError("Unsupported key")

        if phase == "down":
            if name not in self.pressed_keys:
                self.keyboard.press(key)
                self.pressed_keys[name] = key
        elif phase == "up":
            pressed_key = self.pressed_keys.pop(name, None)
            if pressed_key is not None:
                self.keyboard.release(pressed_key)
        elif phase == "tap":
            self.keyboard.press(key)
            self.keyboard.release(key)
        else:
            raise ValueError("Key phase must be down, up, or tap")

    def release_all(self):
        for key in self.pressed_keys.values():
            self.keyboard.release(key)
        self.pressed_keys.clear()
