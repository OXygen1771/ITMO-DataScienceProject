import logging

from textual.app import ComposeResult, on
from textual.containers import Grid
from textual.content import Content
from textual.screen import ModalScreen
from textual.widgets import Label, Button


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class ConfirmModal(ModalScreen[bool]):
    """Screen with a dialog to confirm or dismiss a given action."""

    def __init__(
        self,
        label_text: Content | str,
        yes_button_text: Content | str = "YES",
        no_button_text: Content | str = "NO",
        *args,
        **kwargs,
    ) -> None:
        """Initialize a confirmation modal with the given dialogue text

        :param label_text: Text of the question
        :type label_text: Content | str
        :param yes_button_text: Text of the "confirm" button
        :type yes_button_text: Content | str
        :param no_button_text: Text of the "cancel" button
        :type no_button_text: Content | str
        """

        self.label_text: Content | str = label_text
        self.yes_button_text: Content | str = yes_button_text
        self.no_button_text: Content | str = no_button_text

        super().__init__(*args, **kwargs)

    def compose(self) -> ComposeResult:
        with Grid(id="modal-dialog"):
            yield Label(self.label_text, id="modal-question")
            yield Button(
                self.yes_button_text,
                variant="warning",
                id="modal-yes",
                classes="modal-button",
            )
            yield Button(
                self.no_button_text,
                variant="primary",
                id="modal-no",
                classes="modal-button",
            )

    @on(Button.Pressed)
    def answer(self, message: Button.Pressed) -> None:
        if message.button.id == "modal-yes":
            self.dismiss(True)
        else:
            self.dismiss(False)
