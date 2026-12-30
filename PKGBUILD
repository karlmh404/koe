pkgname=koe
pkgver=0.1.1
pkgrel=1
pkgdesc='Shortcut-first voice organizer for Linux'
arch=('any')
license=('MIT')
depends=('python' 'pipewire' 'libnotify')
optdepends=('ollama: intelligent local task extraction' 'rofi: task popup' 'wofi: alternative task popup' 'whisper-cpp: local speech recognition (requires a multilingual model)')
source=('koe.py' 'koe-reminders.service' 'koe-reminders.timer' 'LICENSE' 'README.md')
package() {
  install -Dm755 koe.py "$pkgdir/usr/bin/koe"
  install -Dm644 koe-reminders.service "$pkgdir/usr/lib/systemd/user/koe-reminders.service"
  install -Dm644 koe-reminders.timer "$pkgdir/usr/lib/systemd/user/koe-reminders.timer"
  install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
  install -Dm644 README.md "$pkgdir/usr/share/doc/$pkgname/README.md"
}

sha256sums=(
  'a94773104dbdbebab38ec447a1bf31b0573b1c1f25e0385b78b94a12895ba9ed'
  '53318f478ff4beae0e1230efd03159e5a31a11e28a797f2a07248c35762ef7af'
  'b4017edbc2ca18ba812344460f480bf6b05e8da7bdd9634ee85ed5d452833799'
  'b85f58048ace1c3760ed81ac7f921c5af9116026776ebdff1f933cc9d9e3570d'
  '3e318eef96c8df3f37db79188e70f8ecf84376d1aa93448a59d56805069fb4e5'
)
