__all__ = [
	"OKPanel", "WarningPanel", "ErrorPanel"
]

from typing import Optional

from rich.padding import PaddingDimensions
from rich.panel import Panel


class MyPanel(Panel):
	"""A wrapper for the rich Panel class which sets some default parameters."""
	def __init__(
			self,
			*args,
			expand: Optional[bool] = False,
			padding: Optional[PaddingDimensions] = 2,
			highlight: bool = True,
			**kwargs
	)-> None:
		super().__init__(
			*args,
			expand=expand,
			padding=padding,
			highlight=highlight,
		    **kwargs
		)
		self.expand = expand
		self.padding = padding
		self.highlight = highlight


class OKPanel(MyPanel):
	"""A wrapper for the rich Panel class which creates an "OK!" panel."""
	def __init__(self, *args, **kwargs) -> None:
		super().__init__(
			*args,
			border_style="green",
			title="All OK!",
			**kwargs
		)


class WarningPanel(MyPanel):
	"""A wrapper for the rich Panel class which creates a warning panel."""

	def __init__(self, *args, **kwargs) -> None:
		super().__init__(
			*args,
			border_style="yellow",
			title="Not [italic]quite[/italic] ok!",
			**kwargs
		)


class ErrorPanel(MyPanel):
	"""A wrapper for the rich Panel class which creates an error panel."""

	def __init__(self, *args, **kwargs) -> None:
		super().__init__(
			*args,
			border_style="red",
			title="Something's definitely [bold red]NOT[/bold red] ok :(",
			**kwargs
		)
