// Предпросмотр загружаемых изображений в админ-панели

document.addEventListener('DOMContentLoaded', () => {
  const fieldsets = document.querySelectorAll('fieldset.module.aligned');

  fieldsets.forEach((fieldset) => {
    const inputs = fieldset.querySelectorAll('input[type="file"]');

    inputs.forEach((input) => {
      const fieldName = input.name;
      const thumbnail = fieldset.querySelector(`#${fieldName}_thumbnail`);
      if (!thumbnail) return;

      input.addEventListener('change', (event) => {
        const file = event.target.files[0];
        if (!file) {
          thumbnail.src = '';
          thumbnail.style.display = 'none';
          return;
        }
        const reader = new FileReader();
        reader.onload = (readerEvent) => {
          thumbnail.src = readerEvent.target.result;
          thumbnail.style.display = 'block';
        };
        reader.readAsDataURL(file);
      });
    });
  });
});
