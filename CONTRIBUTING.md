# Contributing to Alphalens Factor Analysis Framework

Thank you for your interest in contributing to the Alphalens Factor Analysis Framework! This document provides guidelines for contributing to the project.

## Code of Conduct

This project adheres to a code of conduct that encourages respectful collaboration. By participating, you are expected to uphold this code.

## How to Contribute

### Reporting Issues

If you find a bug or have a suggestion for improvement:

1. **Check existing issues** first to avoid duplicates
2. **Use the issue template** when creating new issues
3. **Provide detailed information** including:
   - Python version and operating system
   - Package versions (run `pip freeze` if helpful)
   - Steps to reproduce the issue
   - Expected vs actual behavior
   - Sample code or data (if applicable)

### Submitting Changes

#### For Small Changes
- Fork the repository
- Create a feature branch (`git checkout -b feature/amazing-feature`)
- Make your changes
- Add tests if applicable
- Update documentation if needed
- Submit a pull request

#### For Large Changes
- Open an issue first to discuss the proposed changes
- Get feedback from maintainers before starting work
- Follow the same process as small changes once approved

## Development Setup

### Prerequisites
- Python 3.7 or higher
- Git

### Setup Steps

1. **Fork and clone the repository**:
   ```bash
   git clone https://github.com/your-username/alphalens-factor-analysis.git
   cd alphalens-factor-analysis
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # If available
   ```

4. **Install the package in development mode**:
   ```bash
   pip install -e .
   ```

5. **Run tests to verify setup**:
   ```bash
   python -m pytest tests/ -v
   ```

## Coding Standards

### Python Style
- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) style guide
- Use [Black](https://github.com/psf/black) for code formatting (line length: 88)
- Use [isort](https://pycqa.github.io/isort/) for import sorting
- Use type hints where appropriate

### Documentation
- Write clear docstrings for all public functions and classes
- Use [Google style](https://sphinxcontrib-napoleon.readthedocs.io/en/latest/example_google.html) docstrings
- Update README.md for user-facing changes
- Add examples for new features

### Testing
- Write tests for new functionality
- Maintain or improve test coverage
- Use descriptive test names
- Include both unit and integration tests where appropriate

## Code Quality Checks

Before submitting a pull request, ensure:

```bash
# Format code
black .
isort .

# Run linting
flake8 .

# Run tests
python -m pytest tests/ -v --cov=alphalens_factor_analysis_workflow

# Check type hints
mypy alphalens_factor_analysis_workflow.py
```

## Commit Guidelines

### Commit Message Format
```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

### Types
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

### Examples
```bash
git commit -m "feat(analysis): add sector-based factor analysis"
git commit -m "fix(workflow): handle missing data in IC calculation"
git commit -m "docs: update API reference for new parameters"
```

## Pull Request Guidelines

### Before Submitting
- [ ] Code follows project style guidelines
- [ ] Tests pass locally
- [ ] Documentation is updated
- [ ] Commit messages follow guidelines
- [ ] No merge conflicts with main branch

### Pull Request Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Code refactoring
- [ ] Other (please describe)

## Testing
- [ ] Tests added/updated
- [ ] All tests pass
- [ ] Manual testing completed

## Documentation
- [ ] README updated
- [ ] Docstrings updated
- [ ] Examples added/updated

## Breaking Changes
List any breaking changes and migration steps

## Additional Notes
Any additional context or notes for reviewers
```

## Feature Development Guidelines

### Adding New Factor Types
When adding new factor types:

1. **Extend the base class** with a new method like `create_xyz_factor()`
2. **Follow naming conventions**: Use descriptive parameter names
3. **Add comprehensive docstrings** with parameter descriptions and examples
4. **Include validation** for input parameters
5. **Add unit tests** covering normal and edge cases
6. **Update examples** demonstrating the new factor type
7. **Document performance characteristics** if applicable

### Adding New Analysis Features
When adding analysis features:

1. **Maintain compatibility** with existing analysis pipeline
2. **Handle missing data gracefully**
3. **Provide meaningful error messages**
4. **Add appropriate visualizations** if applicable
5. **Include statistical tests** where relevant
6. **Document interpretation guidelines**

### Performance Considerations
- Profile code for performance bottlenecks
- Use vectorized operations where possible
- Consider memory usage for large datasets
- Document computational complexity
- Add performance tests for critical paths

## Documentation Guidelines

### API Documentation
- Use Google-style docstrings
- Include parameter types and descriptions
- Provide usage examples
- Document return values
- Note any side effects or exceptions

### User Documentation
- Write clear, beginner-friendly explanations
- Include practical examples
- Provide troubleshooting guides
- Keep examples up-to-date with code changes

### Code Comments
- Focus on explaining *why*, not *what*
- Use comments for complex algorithms or business logic
- Avoid obvious comments
- Keep comments up-to-date with code changes

## Testing Guidelines

### Test Structure
```python
def test_function_name():
    """Test description explaining what is being tested."""
    # Arrange - set up test data
    
    # Act - execute the function being tested
    
    # Assert - verify the expected behavior
```

### Test Categories
- **Unit Tests**: Test individual functions in isolation
- **Integration Tests**: Test component interactions
- **End-to-End Tests**: Test complete workflows
- **Performance Tests**: Test computational performance
- **Data Tests**: Test with various data scenarios

### Test Data
- Use synthetic data for predictable testing
- Include edge cases (empty data, single asset, etc.)
- Test with different data frequencies and date ranges
- Consider memory constraints in test data size

## Release Process

### Version Numbers
Follow [Semantic Versioning](https://semver.org/):
- MAJOR.MINOR.PATCH
- MAJOR: Breaking changes
- MINOR: New features (backward compatible)
- PATCH: Bug fixes (backward compatible)

### Release Checklist
1. Update version numbers
2. Update CHANGELOG.md
3. Run full test suite
4. Update documentation
5. Create release notes
6. Tag release in Git
7. Publish to PyPI (if applicable)

## Getting Help

### Communication Channels
- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General questions and community discussion
- **Email**: Maintainer contact for sensitive issues

### Resources
- [Project Documentation](docs/)
- [Examples Gallery](examples/)
- [Best Practices Guide](docs/best_practices.md)

## Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes
- Git commit history
- Special recognition for significant contributions

Thank you for contributing to the Alphalens Factor Analysis Framework! Your contributions help make quantitative research more accessible to the community.