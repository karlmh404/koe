pkgname=koe
pkgver=0.2.3
pkgrel=1
pkgdesc='Shortcut-first voice organizer for Linux'
arch=('any')
license=('MIT')
depends=('python' 'pipewire' 'libnotify')
optdepends=('gtk4: native calendar' 'python-gobject: GTK bindings' 'ollama: intelligent local task extraction' 'rofi: task popup' 'wofi: alternative task popup' 'whisper-cpp: local speech recognition (requires a multilingual model)')
source=('koe.py' 'koe_ui.py' 'koe-reminders.service' 'koe-reminders.timer' 'LICENSE' 'README.md')
package() {
  install -Dm644 koe_ui.py "$pkgdir/usr/lib/koe/koe_ui.py"
  install -Dm755 koe.py "$pkgdir/usr/bin/koe"
  install -Dm644 koe-reminders.service "$pkgdir/usr/lib/systemd/user/koe-reminders.service"
  install -Dm644 koe-reminders.timer "$pkgdir/usr/lib/systemd/user/koe-reminders.timer"
  install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
  install -Dm644 README.md "$pkgdir/usr/share/doc/$pkgname/README.md"
}

sha256sums=(
  'e68a928835aa01a6336c23b6084f666395061d8d88382590303460f1d6a76519'
  '7dce16fc15cd65c82c7f2ae1f24564961ca27fb2b3ba4234e47044c0ac80ba79'
  '53318f478ff4beae0e1230efd03159e5a31a11e28a797f2a07248c35762ef7af'
  'b4017edbc2ca18ba812344460f480bf6b05e8da7bdd9634ee85ed5d452833799'
  'b85f58048ace1c3760ed81ac7f921c5af9116026776ebdff1f933cc9d9e3570d'
  'b6e38dedad3cd6e6eba588bd27bdea051071d5ffddab4e30cbfb183c78b46448'
)
