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