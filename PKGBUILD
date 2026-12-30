pkgname=koe
pkgver=0.3.1
pkgrel=1
pkgdesc='Shortcut-first voice organizer for Linux'
arch=('any')
license=('MIT')
depends=('python' 'pipewire' 'libnotify')
optdepends=('gtk4: native calendar' 'python-gobject: GTK bindings' 'ollama: intelligent local task extraction' 'rofi: task popup' 'wofi: alternative task popup' 'whisper-cpp: local speech recognition (requires a multilingual model)')
source=('koe.py' 'koe_ui.py' 'koe-reminders.service' 'koe-reminders.timer' 'LICENSE' 'README.md' 'koe_asr.py' 'koe_asr.cpp' 'koe-asr.service' 'koe-asr.socket')
package() {
  install -Dm644 koe_asr.py "$pkgdir/usr/lib/koe/koe_asr.py"
  install -Dm644 koe_asr.cpp "$pkgdir/usr/share/koe/koe_asr.cpp"
  install -Dm644 koe-asr.service "$pkgdir/usr/lib/systemd/user/koe-asr.service"
  install -Dm644 koe-asr.socket "$pkgdir/usr/lib/systemd/user/koe-asr.socket"

  install -Dm644 koe_ui.py "$pkgdir/usr/lib/koe/koe_ui.py"
  install -Dm755 koe.py "$pkgdir/usr/bin/koe"
  install -Dm644 koe-reminders.service "$pkgdir/usr/lib/systemd/user/koe-reminders.service"
  install -Dm644 koe-reminders.timer "$pkgdir/usr/lib/systemd/user/koe-reminders.timer"
  install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
  install -Dm644 README.md "$pkgdir/usr/share/doc/$pkgname/README.md"
}

sha256sums=(
  '5f031df465cb282c3704306d0a6dcc8c46487c563e95f885ac6036dd5fbc00c1'
  '7dce16fc15cd65c82c7f2ae1f24564961ca27fb2b3ba4234e47044c0ac80ba79'
  '53318f478ff4beae0e1230efd03159e5a31a11e28a797f2a07248c35762ef7af'
  'b4017edbc2ca18ba812344460f480bf6b05e8da7bdd9634ee85ed5d452833799'
  'b85f58048ace1c3760ed81ac7f921c5af9116026776ebdff1f933cc9d9e3570d'
  'b6e38dedad3cd6e6eba588bd27bdea051071d5ffddab4e30cbfb183c78b46448'
  '8702621336b116b74dfedb9f592670cfc84d90cb24e1a3c2918b2a858068c84c'
  '7dcfd921ec7d67b27f91c8c70c7db6834acf83e28e621adba3167c57693654d2'
  'f898f5cf8e7c0ead604fe5ebe41e80ebf9d542e3ee5546550e3d3c6ccfe4c091'
  '6be2a5b6125deb4489457cc89e665d14a724b78b3679de2285504ceba6e10b71'
)
