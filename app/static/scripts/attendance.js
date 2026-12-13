document.addEventListener('DOMContentLoaded', function () {
    const table = document.getElementById('attendanceTable');
    if (!table) return;

    table.querySelectorAll('.day-head').forEach(function (th) {
        th.addEventListener('click', function () {
            const working = !th.classList.contains('off');
            fetch('/toggle_day', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ date: th.dataset.date, working: !working })
            }).then(function () { location.reload(); });
        });
    });

    let timer = null;
    table.querySelectorAll('input[type=number]').forEach(function (input) {
        input.addEventListener('input', function () {
            clearTimeout(timer);
            timer = setTimeout(saveAll, 800);
        });
    });

    function saveAll() {
        const updates = [];
        table.querySelectorAll('tbody tr[data-id]').forEach(function (row) {
            const id = Number(row.dataset.id);
            row.querySelectorAll('input[type=number]').forEach(function (input) {
                updates.push({
                    student_id: id,
                    date: input.dataset.date,
                    hours: Number(input.value || 0)
                });
            });
        });
        fetch('/save_attendance', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ updates: updates })
        }).then(function () { location.reload(); });
    }
});
