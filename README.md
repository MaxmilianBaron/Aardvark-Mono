# Aardvark Mono

<a href="https://github.com/MaxmilianBaron/Aardvark-Mono/releases/latest/download/Aardvark-Mono-Windows.zip"><img src="media/windows-download.png" alt="Download for Windows" width="304"></a>

A fixed-width pixel display font from [Aardvarkland: Anthill](https://github.com/MaxmilianBaron/Aardvarkland-Anthill-Demo).

Extract the ZIP, open AardvarkMono-Regular.ttf, and select **Install**.

Regular covers the 95 printable ASCII characters, with distinct uppercase and lowercase glyphs.

## Specimen

![Aardvark Mono Regular showing uppercase and lowercase A to Z, digits 0 to 9, and all printable ASCII punctuation](media/aardvark-mono-specimen.png)

## Build from source

With Rust, Python and FontTools installed, run:

```powershell
python tools/build_aardvark_mono.py
```

The script generates fonts/AardvarkMono-Regular.ttf from the Rust glyph data.
If rustc is outside PATH, set RUSTC to its location.

## License

[Aardvark Mono license](LICENSE.txt). All rights reserved.
