import { loadTasks, saveTasks, clearTasks } from '../utils/taskStorage';

// Mock localStorage
const mockLocalStorage = (() => {
  let store = {};
  return {
    getItem: (key) => store[key] || null,
    setItem: (key, value) => {
      store[key] = value.toString();
    },
    removeItem: (key) => {
      delete store[key];
    },
    clear: () => {
      store = {};
    },
    getStore: () => store
  };
})();

describe('taskStorage', () => {
  beforeEach(() => {
    global.localStorage = mockLocalStorage;
    clearTasks(); // Ensure clean state before each test
  });

  afterEach(() => {
    clearTasks(); // Clean up after each test
  });

  describe('saveTasks', () => {
    test('should save tasks to localStorage', () => {
      const tasks = [
        { id: 1, text: 'Test task', completed: false, priority: 'medium' },
        { id: 2, text: 'Another task', completed: true, priority: 'high' }
      ];

      saveTasks(tasks);

      const savedData = localStorage.getItem('todo-app-tasks');
      expect(savedData).not.toBeNull();

      const parsedTasks = JSON.parse(savedData);
      expect(parsedTasks).toEqual(tasks);
    });

    test('should handle empty task array', () => {
      saveTasks([]);

      const savedData = localStorage.getItem('todo-app-tasks');
      expect(savedData).toBe('[]');
    });

    test('should throw error when localStorage is unavailable', () => {
      // Temporarily disable localStorage
      const originalSetItem = localStorage.setItem;
      localStorage.setItem = () => {
        throw new Error('Quota exceeded');
      };

      expect(() => {
        saveTasks([{ id: 1, text: 'Test', completed: false }]);
      }).toThrow('Quota exceeded');

      // Restore original method
      localStorage.setItem = originalSetItem;
    });
  });

  describe('loadTasks', () => {
    test('should load tasks from localStorage', () => {
      const tasks = [
        { id: 1, text: 'Test task', completed: false, priority: 'medium' },
        { id: 2, text: 'Another task', completed: true, priority: 'high' }
      ];

      localStorage.setItem('todo-app-tasks', JSON.stringify(tasks));

      const loadedTasks = loadTasks();
      expect(loadedTasks).toEqual(tasks);
    });

    test('should return empty array when no tasks exist', () => {
      const loadedTasks = loadTasks();
      expect(loadedTasks).toEqual([]);
    });

    test('should return empty array when localStorage is corrupted', () => {
      localStorage.setItem('todo-app-tasks', 'invalid json');

      const loadedTasks = loadTasks();
      expect(loadedTasks).toEqual([]);
    });

    test('should handle localStorage errors gracefully', () => {
      // Temporarily disable localStorage
      const originalGetItem = localStorage.getItem;
      localStorage.getItem = () => {
        throw new Error('Storage unavailable');
      };

      const loadedTasks = loadTasks();
      expect(loadedTasks).toEqual([]);

      // Restore original method
      localStorage.getItem = originalGetItem;
    });
  });

  describe('clearTasks', () => {
    test('should remove tasks from localStorage', () => {
      saveTasks([{ id: 1, text: 'Test', completed: false }]);
      expect(localStorage.getItem('todo-app-tasks')).not.toBeNull();

      clearTasks();
      expect(localStorage.getItem('todo-app-tasks')).toBeNull();
    });

    test('should handle missing tasks gracefully', () => {
      clearTasks(); // Should not throw an error
      expect(localStorage.getItem('todo-app-tasks')).toBeNull();
    });
  });
});