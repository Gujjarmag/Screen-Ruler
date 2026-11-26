# Screen Ruler

An always-on-top ruler for Windows that you can place anywhere on screen. It's built for checking PDF drawings row by row.
## Run

Requires Python 3 (tkinter is included). No other packages.

```
pythonw ruler.pyw
```

For a clickable app, create a shortcut with the target `pythonw.exe "path\to\ruler.pyw"` and set its icon to `ruler.ico`.

## Controls

| Action | How |
|---|---|
| Move | Drag the bar |
| Resize | Drag the right or bottom edge, or use the mouse wheel (length) and Ctrl + wheel (thickness) |
| Next / previous row | Down / Up (jumps by the ruler's thickness, so set the thickness to one row) |
| Fine move | Shift + arrow keys (1 px) |
| Vertical / horizontal | R |
| Colour, opacity, close | Right-click |
| Close | Esc |

Click the bar once before using the keyboard.

## Self-test

```
python ruler.pyw --test
```
