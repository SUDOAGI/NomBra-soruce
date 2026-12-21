from __future__ import annotations
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
class Installer(tk.Tk):
    def __init__(self):
        super().__init__();self.title("NomBra Infinity Setup");self.geometry("620x390");self.resizable(False,False)
        self.path=tk.StringVar(value=str(__import__("pathlib").Path.home()/"Applications"/"NomBra"))
        ttk.Label(self,text="NOMBrA INFINITY",font=("Segoe UI",24,"bold")).pack(pady=(30,4))
        ttk.Label(self,text="V5 · Installation wizard",font=("Segoe UI",11)).pack()
        ttk.Label(self,text="Choose an installation folder",font=("Segoe UI",12,"bold")).pack(anchor="w",padx=40,pady=(35,8))
        row=ttk.Frame(self);row.pack(fill="x",padx=40);ttk.Entry(row,textvariable=self.path).pack(side="left",fill="x",expand=True);ttk.Button(row,text="Browse…",command=self.browse).pack(side="left",padx=8)
        ttk.Label(self,text="Setup downloads a signed, precompiled release. It does not compile Python on your computer.",wraplength=530).pack(padx=40,pady=18)
        self.status=ttk.Label(self,text="Release source: configure signed GitHub Releases manifest");self.status.pack(pady=8)
        buttons=ttk.Frame(self);buttons.pack(side="bottom",fill="x",padx=40,pady=25);ttk.Button(buttons,text="Cancel",command=self.destroy).pack(side="right");ttk.Button(buttons,text="Continue",command=self.install).pack(side="right",padx=8)
    def browse(self):
        p=filedialog.askdirectory()
        if p:self.path.set(p)
    def install(self):
        messagebox.showerror("Release not configured","The signed release URL and pinned public verification key must be configured by the publisher before installation can proceed. This source build will not install an unverified package.")
def main():Installer().mainloop()
if __name__=="__main__":main()
