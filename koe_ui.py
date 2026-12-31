import datetime as dt
import sqlite3

import gi
gi.require_version("Gtk", "4.0")

from gi.repository import Gtk, Gdk


def run(c, core):
    app = Gtk.Application(
        application_id="io.github.karlmh404.koe"
    )

    def activate(app):
        existing = app.get_active_window()
        if existing:
            existing.present()
            return

        window = Gtk.ApplicationWindow(application=app)
        window.set_title("Koe")
        window.set_default_size(720, 520)

        header = Gtk.HeaderBar()
        title = Gtk.Label(label="koe.")
        title.add_css_class("title-3")
        header.set_title_widget(title)
        window.set_titlebar(header)

        root = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=14
        )

        for side in (
            "top", "bottom", "start", "end"
        ):
            getattr(root, "set_margin_" + side)(16)

        window.set_child(root)

        content = Gtk.Box(spacing=20)
        content.set_vexpand(True)
        root.append(content)

        left = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=12
        )
        content.append(left)

        calendar = Gtk.Calendar()
        left.append(calendar)

        date_label = Gtk.Label(xalign=0)
        date_label.add_css_class("dim-label")
        left.append(date_label)

        right = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=12
        )
        right.set_hexpand(True)
        content.append(right)

        view = Gtk.DropDown.new_from_strings([
            "Agenda",
            "Selected day",
            "Notes",
            "Completed",
            "Needs review"
        ])
        right.append(view)

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(
            Gtk.PolicyType.NEVER,
            Gtk.PolicyType.AUTOMATIC
        )
        scroll.set_vexpand(True)
        right.append(scroll)

        listing = Gtk.ListBox()
        listing.set_selection_mode(Gtk.SelectionMode.NONE)
        listing.add_css_class("boxed-list")
        scroll.set_child(listing)

        status = Gtk.Label(xalign=0, wrap=True)
        status.add_css_class("dim-label")
        right.append(status)

        def selected_date():
            date = calendar.get_date()
            return dt.date(
                date.get_year(),
                date.get_month(),
                date.get_day_of_month()
            )

        def local_day(value):
            if not value:
                return None

            return dt.datetime.fromisoformat(value).astimezone(
                core.timezone(c)
            ).date()

        def change_status(item_id, new_status):
            with core.connect() as db:
                db.execute(
                    "UPDATE items SET status=? WHERE id=?",
                    (new_status, item_id)
                )
            refresh()


        def edit(row):
            dialog = Gtk.Dialog(
                title="Edit item",
                transient_for=window,
                modal=True
            )

            dialog.set_default_size(420, -1)

            delete = dialog.add_button(
                "Delete", Gtk.ResponseType.REJECT
            )
            delete.add_css_class("destructive-action")

            dialog.add_button(
                "Cancel", Gtk.ResponseType.CANCEL
            )

            save = dialog.add_button(
                "Save", Gtk.ResponseType.OK
            )
            save.add_css_class("suggested-action")

            body = Gtk.Box(
                orientation=Gtk.Orientation.VERTICAL,
                spacing=12
            )

            for side in ("top", "bottom", "start", "end"):
                getattr(body, "set_margin_" + side)(18)

            dialog.get_content_area().append(body)

            def field(label, value, placeholder=""):
                box = Gtk.Box(
                    orientation=Gtk.Orientation.VERTICAL,
                    spacing=5
                )

                box.append(Gtk.Label(label=label, xalign=0))

                control = Gtk.Entry()
                control.set_text(value or "")
                control.set_placeholder_text(placeholder)
                control.set_hexpand(True)
                box.append(control)
                body.append(box)

                return control

            def format_time(value):
                if not value:
                    return ""

                return dt.datetime.fromisoformat(value).astimezone(
                    core.timezone(c)
                ).strftime("%Y-%m-%d %H:%M")

            title = field("Title", row["title"])

            body.append(Gtk.Label(label="Type", xalign=0))

            kinds = ["task", "deadline", "event", "note"]

            item_kind = Gtk.DropDown.new_from_strings([
                "Task", "Deadline", "Event", "Note"
            ])

            item_kind.set_selected(kinds.index(row["kind"]))
            body.append(item_kind)

            due = field(
                "Due date", format_time(row["due"]),
                "YYYY-MM-DD HH:MM"
            )

            reminder = field(
                "Reminder", format_time(row["reminder"]),
                "YYYY-MM-DD HH:MM"
            )

            def type_changed(*args):
                enabled = item_kind.get_selected() != 3
                due.set_sensitive(enabled)
                reminder.set_sensitive(enabled)

            item_kind.connect("notify::selected", type_changed)
            type_changed()

            if row["uncertainty"]:
                warning = Gtk.Label(
                    label=row["uncertainty"],
                    wrap=True, xalign=0
                )
                warning.add_css_class("dim-label")
                body.append(warning)

            original = Gtk.Expander(label="Original transcript")

            transcript = Gtk.Label(
                label=row["original"],
                selectable=True,
                wrap=True,
                xalign=0
            )
            transcript.set_max_width_chars(42)
            original.set_child(transcript)
            body.append(original)

            error = Gtk.Label(wrap=True, xalign=0)
            error.add_css_class("error")
            error.set_visible(False)
            body.append(error)

            def confirm_delete():
                confirm = Gtk.MessageDialog(
                    transient_for=dialog,
                    modal=True,
                    text="Delete this item?",
                    secondary_text="This cannot be undone."
                )

                confirm.add_button(
                    "Cancel", Gtk.ResponseType.CANCEL
                )

                remove = confirm.add_button(
                    "Delete", Gtk.ResponseType.OK
                )
                remove.add_css_class("destructive-action")

                def deleted(_, response):
                    confirm.destroy()

                    if response == Gtk.ResponseType.OK:
                        try:
                            core.delete_item(row["id"])
                        except (RuntimeError, sqlite3.Error) as e:
                            error.set_label(str(e))
                            error.set_visible(True)
                            return

                        dialog.destroy()
                        refresh()

                confirm.connect("response", deleted)
                confirm.present()

            def response(_, answer):
                if answer == Gtk.ResponseType.REJECT:
                    confirm_delete()
                    return

                if answer != Gtk.ResponseType.OK:
                    dialog.destroy()
                    return

                selected = kinds[item_kind.get_selected()]
                note = selected == "note"

                try:
                    core.edit_item(
                        row["id"],
                        title.get_text(),
                        selected,
                        "" if note else due.get_text(),
                        "" if note else reminder.get_text(),
                        c
                    )
                except (
                    ValueError, RuntimeError, sqlite3.Error
                ) as e:
                    error.set_label(str(e))
                    error.set_visible(True)
                    return

                dialog.destroy()
                refresh()

            dialog.connect("response", response)
            dialog.set_default_response(Gtk.ResponseType.OK)
            dialog.present()

        def refresh(*args):
            while listing.get_first_child():
                listing.remove(listing.get_first_child())

            day = selected_date()
            date_label.set_text(
                day.strftime("%A, %d %B %Y")
            )

            rows = core.list_items(c, True)
            calendar.clear_marks()

            for row in rows:
                if row["status"] != "open":
                    continue

                for field in (("due",) if row["due"] else ("reminder",)):
                    date = local_day(row[field])
                    if date and (
                        date.year, date.month
                    ) == (day.year, day.month):
                        calendar.mark_day(date.day)

            mode = view.get_selected()
            shown = 0

            for row in rows:
                if mode == 3:
                    if row["status"] != "done":
                        continue
                else:
                    if row["status"] != "open":
                        continue

                    if mode == 4:
                        if not row["uncertainty"]:
                            continue
                    elif mode == 2:
                        if row["kind"] != "note":
                            continue
                    elif row["kind"] == "note":
                        continue

                    if mode == 1 and day != local_day(
                        row["due"] or row["reminder"]
                    ):
                        continue

                item = Gtk.Box(spacing=10)

                for side in (
                    "top", "bottom", "start", "end"
                ):
                    getattr(item, "set_margin_" + side)(10)

                labels = Gtk.Box(
                    orientation=Gtk.Orientation.VERTICAL,
                    spacing=5
                )
                labels.set_hexpand(True)
                item.append(labels)

                name = Gtk.Label(
                    label=row["title"],
                    xalign=0,
                    wrap=True
                )
                name.add_css_class("heading")
                labels.append(name)

                details = []

                if row["due"]:
                    details.append(
                        "Due: " + core.local_date(row["due"], c)
                    )

                if row["reminder"]:
                    details.append(
                        "Reminder: " +
                        core.local_date(row["reminder"], c)
                    )

                if row["uncertainty"]:
                    details.append("⚠ " + row["uncertainty"])

                if details:
                    info = Gtk.Label(
                        label="\n".join(details),
                        xalign=0,
                        wrap=True
                    )
                    info.add_css_class("dim-label")
                    labels.append(info)

                if row["kind"] == "note":
                    if row["original"] != row["title"]:
                        original = Gtk.Label(
                            label=row["original"],
                            xalign=0,
                            wrap=True
                        )
                        labels.append(original)


                edit_button = Gtk.Button.new_from_icon_name(
                    "document-edit-symbolic"
                )
                edit_button.set_tooltip_text("Edit item")
                edit_button.set_valign(Gtk.Align.CENTER)
                edit_button.connect(
                    "clicked", lambda _, r=row: edit(r)
                )
                item.append(edit_button)

                done = row["status"] == "done"

                button = Gtk.Button(
                    label="Reopen" if done else "✓"
                )
                button.set_valign(Gtk.Align.CENTER)
                button.connect(
                    "clicked",
                    lambda _, i=row["id"], d=done:
                        change_status(
                            i, "open" if d else "done"
                        )
                )

                item.append(button)
                listing.append(item)
                shown += 1

            status.set_text(
                f"{shown} item{'s' if shown != 1 else ''}"
                if shown else "Nothing here yet."
            )

        form = Gtk.Box(spacing=8)
        root.append(form)

        entry = Gtk.Entry()
        entry.set_placeholder_text("New task or note…")
        entry.set_hexpand(True)
        form.append(entry)

        kind = Gtk.DropDown.new_from_strings([
            "Task", "Note"
        ])
        form.append(kind)

        add = Gtk.Button(label="Add")
        add.add_css_class("suggested-action")
        form.append(add)

        def create(*args):
            text = entry.get_text().strip()
            if not text:
                return

            note = kind.get_selected() == 1
            date = selected_date()

            due = None if note else core.stamp(
                dt.datetime.combine(
                    date,
                    dt.time(c["default_reminder_hour"]),
                    core.timezone(c)
                )
            )

            with core.connect() as db:
                db.execute(
                    """INSERT INTO items
                    (title,kind,due,reminder,created,original)
                    VALUES (?,?,?,?,?,?)""",
                    (
                        text,
                        "note" if note else "task",
                        due,
                        due,
                        core.stamp(core.now(c)),
                        text
                    )
                )

            entry.set_text("")
            view.set_selected(2 if note else 0)
            refresh()

        def day_changed(*args):
            view.set_selected(1)
            refresh()

        add.connect("clicked", create)
        entry.connect("activate", create)
        view.connect("notify::selected", refresh)
        calendar.connect("notify::date", day_changed)

        keys = Gtk.EventControllerKey()

        def key_pressed(_, keyval, keycode, state):
            if keyval == Gdk.KEY_Escape:
                window.close()
                return True
            return False

        keys.connect("key-pressed", key_pressed)
        window.add_controller(keys)

        refresh()
        window.present()

    app.connect("activate", activate)
    app.run([])
