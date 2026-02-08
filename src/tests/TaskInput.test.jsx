import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import '@testing-library/jest-dom';
import TaskInput from '../components/TaskInput';

// Mock the onAddTask function
const mockOnAddTask = jest.fn();

describe('TaskInput Component', () => {
  beforeEach(() => {
    mockOnAddTask.mockClear();
  });

  test('renders input field and submit button', () => {
    render(<TaskInput onAddTask={mockOnAddTask} />);

    const inputField = screen.getByLabelText(/enter a new task/i);
    const addButton = screen.getByRole('button', { name: /add task/i });
    const prioritySelect = screen.getByLabelText(/select task priority/i);

    expect(inputField).toBeInTheDocument();
    expect(addButton).toBeInTheDocument();
    expect(prioritySelect).toBeInTheDocument();
  });

  test('allows text input', () => {
    render(<TaskInput onAddTask={mockOnAddTask} />);

    const inputField = screen.getByLabelText(/enter a new task/i);
    fireEvent.change(inputField, { target: { value: 'New task' } });

    expect(inputField.value).toBe('New task');
  });

  test('calls onAddTask with task data when form is submitted', () => {
    render(<TaskInput onAddTask={mockOnAddTask} />);

    const inputField = screen.getByLabelText(/enter a new task/i);
    fireEvent.change(inputField, { target: { value: 'New task' } });

    const addButton = screen.getByRole('button', { name: /add task/i });
    fireEvent.click(addButton);

    expect(mockOnAddTask).toHaveBeenCalledWith({
      text: 'New task',
      priority: 'medium' // Default priority
    });
  });

  test('calls onAddTask with selected priority', () => {
    render(<TaskInput onAddTask={mockOnAddTask} />);

    const inputField = screen.getByLabelText(/enter a new task/i);
    fireEvent.change(inputField, { target: { value: 'New task' } });

    const prioritySelect = screen.getByLabelText(/select task priority/i);
    fireEvent.change(prioritySelect, { target: { value: 'high' } });

    const addButton = screen.getByRole('button', { name: /add task/i });
    fireEvent.click(addButton);

    expect(mockOnAddTask).toHaveBeenCalledWith({
      text: 'New task',
      priority: 'high'
    });
  });

  test('does not call onAddTask when input is empty', () => {
    render(<TaskInput onAddTask={mockOnAddTask} />);

    const addButton = screen.getByRole('button', { name: /add task/i });
    fireEvent.click(addButton);

    expect(mockOnAddTask).not.toHaveBeenCalled();
  });

  test('resets input field after successful submission', () => {
    render(<TaskInput onAddTask={mockOnAddTask} />);

    const inputField = screen.getByLabelText(/enter a new task/i);
    fireEvent.change(inputField, { target: { value: 'New task' } });

    const addButton = screen.getByRole('button', { name: /add task/i });
    fireEvent.click(addButton);

    expect(inputField.value).toBe('');
  });

  test('resets priority selection after successful submission', () => {
    render(<TaskInput onAddTask={mockOnAddTask} />);

    const inputField = screen.getByLabelText(/enter a new task/i);
    fireEvent.change(inputField, { target: { value: 'New task' } });

    const prioritySelect = screen.getByLabelText(/select task priority/i);
    fireEvent.change(prioritySelect, { target: { value: 'high' } });

    const addButton = screen.getByRole('button', { name: /add task/i });
    fireEvent.click(addButton);

    // Check that the default priority ('medium') is selected again
    expect(prioritySelect.value).toBe('medium');
  });

  test('submits form when Enter key is pressed', () => {
    render(<TaskInput onAddTask={mockOnAddTask} />);

    const inputField = screen.getByLabelText(/enter a new task/i);
    fireEvent.change(inputField, { target: { value: 'New task' } });
    fireEvent.keyPress(inputField, { key: 'Enter', code: 'Enter' });

    expect(mockOnAddTask).toHaveBeenCalledWith({
      text: 'New task',
      priority: 'medium'
    });
  });
});