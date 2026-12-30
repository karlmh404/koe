pkgname=koe
pkgver=0.1.0
pkgrel=1
pkgdesc='Shortcut-first voice organizer for Linux'
arch=('any')
license=('MIT')
depends=('python' 'pipewire' 'libnotify')
optdepends=('rofi: task popup' 'wofi: alternative task popup' 'whisper.cpp: local speech recognition (requires a multilingual model)')
source=('koe.py' 'koe-reminders.service' 'koe-reminders.timer' 'LICENSE' 'README.md')
package() {
  install -Dm755 koe.py "$pkgdir/usr/bin/koe"
  install -Dm644 koe-reminders.service "$pkgdir/usr/lib/systemd/user/koe-reminders.service"
  install -Dm644 koe-reminders.timer "$pkgdir/usr/lib/systemd/user/koe-reminders.timer"
  install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
  install -Dm644 README.md "$pkgdir/usr/share/doc/$pkgname/README.md"
}

sha256sums=(
  '1fc433e1fe888c561eb61919705cadeda10de3cd0f3a25789b8ab3f6027a4bcb'
  '53318f478ff4beae0e1230efd03159e5a31a11e28a797f2a07248c35762ef7af'
  'b4017edbc2ca18ba812344460f480bf6b05e8da7bdd9634ee85ed5d452833799'
  'b85f58048ace1c3760ed81ac7f921c5af9116026776ebdff1f933cc9d9e3570d'
  '0980bcbf56d04ed2035570902a175b24892202df5c123b4d0a20fd7f9a106c36'
)
