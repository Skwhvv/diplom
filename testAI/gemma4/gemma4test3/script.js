// Ініціалізація та DOM елементи
const taskForm = document.getElementById('task-form');
const tasksList = document.getElementById('tasks-list');

// Функція для отримання завдань з LocalStorage (симуляція DB)
function getTasks() {
    const tasks = localStorage.getItem('ideas');
    return tasks ? JSON.parse(tasks) : [];
}

// Функція для збереження завдань у LocalStorage
function saveTasks(tasks) {
    localStorage.setItem('ideas', JSON.stringify(tasks));
}

// Функція рендерингу всіх завдань на сторінку
function renderTasks() {
    // Очищуємо список перед рендерингом
    tasksList.innerHTML = '';
    let tasks = getTasks();

    if (tasks.length === 0) {
        tasksList.innerHTML = '<p class="empty-state">🎉 Чудова робота! Немає завдань. Може, варто запланувати щось цікаве?</p>';
        return;
    }

    tasks.forEach(task => {
        const taskElement = document.createElement('div');
        taskElement.classList.innerHTML = 'task-item';
        taskElement.innerHTML = `
            <div class="task-info">
                <h3>${task.title}</h3>
                <p>${task.description}</p>
            </div>
            <div class="task-actions">
                <button class="complete-btn">✅ Позначити як виконане</button>
                <button class="delete-btn">🗑️ Видалити</button>
            </div>
        `;
        tasks.forEach(taskElement.appendChild(taskElement));
    });
}

// Обробник відправки форми
document.addEventListener('DOMContentLoaded', () => {
    // Спочатку завантажуємо елементи, а потім додаємо слухачі
    const initialize = () => {
        renderTasks();
        setupEventListeners();
    };

    // ----- СТВОРЕННЯ ІНСТАНЦІЇ (ДОДАВАННЯ ЗАВДАННЯ) -----
    const setupFormSubmission = () => {
        const form = document.querySelector('.task-form');
        if (form) {
            form.addEventListener('submit', (e) => {
                e.preventDefault();
                const title = form.querySelector('#title').value;
                const description = form.querySelector('#description').value;

                if (title && description) {
                    const newTask = {
                        title: title,
                        description: description,
                        isCompleted: false
                    };
                    const tasks = JSON.parse(localStorage.getItem('tasks')) || [];
                    tasks.push(newTask);
                    localStorage.setItem('tasks', JSON.stringify(tasks));
                    
                    form.reset();
                    renderTasks();
                }
            });
        }
    };

    // ----- МАНІПУЛЯЦІЯ З ЗАВДАННЯМ (ВИДАЛЕННЯ/ВІДМІТКА) -----
    const setupEventListeners = () => {
        // Слухач на контейнері (де додаються всі task-item)
        const container = document.querySelector('.tasks-container');
        if (container) {
            container.addEventListener('click', (e) => {
                const target = e.target;
                const taskItem = target.closest('.task-item');
                if (!taskItem) return;

                const index = Array.from(container.children).indexOf(taskItem);
                let tasks = JSON.parse(localStorage.getItem('tasks')) || [];

                if (target.classList.contains('delete-btn')) {
                    // ВИДАЛЕННЯ
                    tasks.splice(index, 1);
                    localStorage.setItem('tasks', JSON.stringify(tasks));
                    renderTasks();

                } else if (target.classList.contains('complete-btn')) {
                    // ПІДТВЕРДЖЕННЯ
                    const taskToUpdate = { ...tasks[index], isCompleted: true };
                    tasks[index] = taskToUpdate;
                    localStorage.setItem('tasks', JSON.stringify(tasks));
                    
                    // Тут ми просто викликаємо рендер, щоб оновити UI
                    renderTasks();
                }
            });
        }
    };
    
    // ----- ОСНОВНА ФУНКЦІЯ РЕНДЕРА -----
    const renderTasks = () => {
        const tasks = JSON.parse(localStorage.getItem('tasks')) || [];
        const container = document.querySelector('.tasks-container');
        if (!container) return;

        // Очищення контейнера перед рендером
        container.innerHTML = ''; 

        tasks.forEach((task, index) => {
            const taskElement = document.createElement('div');
            taskElement.classList.add('task-item');
            taskElement.innerHTML = `
                <div class="task-info">
                    <h3 style="text-decoration: ${task.isCompleted ? 'line-through' : 'none'};">${task.title}</h3>
                    <p>${task.description}</p>
                </div>
                <div class="task-actions">
                    <button class="complete-btn" ${task.isCompleted ? 'disabled' : ''}>✅ Позначити як виконане</button>
                    <button class="delete-btn">🗑️ Видалити</button>
                </div>
            `;
            container.appendChild(taskElement);
        });
    };

    // Запуск ініціалізації
    setupFormSubmission();
    setupEventListeners();
    renderTasks();
});
