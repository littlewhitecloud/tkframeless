# tkframeless
Make tkinter window frameless and with a custom titlebar

```python
from tkframeless import Titlebar
from tkinter import Tk, Label
from tkinter.ttk import Entry

example = Tk()
example.geometry("600x450")

titlebar = Titlebar(example)
title = Label(titlebar, text="Frameless Tkinter Window")
title.pack(side="left", padx=5, pady=5)
entry = Entry(titlebar, width=25)
entry.pack(anchor="center", expand=False, pady = 1)

example.mainloop()
```

<img width="602" height="482" alt="image" src="https://github.com/user-attachments/assets/59df0f13-dbea-4be5-ba05-0d728841ea53" />

