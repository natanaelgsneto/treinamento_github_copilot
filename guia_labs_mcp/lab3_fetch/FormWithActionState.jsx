import { useActionState } from 'react';

const initialState = {
  errors: {},
  message: '',
};

async function submitForm(previousState, formData) {
  await new Promise((resolve) => setTimeout(resolve, 600));

  const name = String(formData.get('name') ?? '').trim();
  const email = String(formData.get('email') ?? '').trim();
  const errors = {};

  if (!name) {
    errors.name = 'Informe seu nome.';
  }

  if (!email) {
    errors.email = 'Informe seu e-mail.';
  } else if (!email.includes('@')) {
    errors.email = 'Informe um e-mail valido.';
  }

  if (Object.keys(errors).length > 0) {
    return {
      errors,
      message: 'Corrija os campos destacados.',
    };
  }

  return {
    errors: {},
    message: `Cadastro realizado para ${name}.`,
  };
}

export default function FormWithActionState() {
  const [state, formAction, isPending] = useActionState(
    submitForm,
    initialState,
  );

  return (
    <form action={formAction}>
      <label htmlFor="name">Nome</label>
      <input id="name" name="name" type="text" />
      {state.errors.name && <span role="alert">{state.errors.name}</span>}

      <label htmlFor="email">E-mail</label>
      <input id="email" name="email" type="email" />
      {state.errors.email && <span role="alert">{state.errors.email}</span>}

      <button type="submit" disabled={isPending}>
        {isPending ? 'Enviando...' : 'Enviar'}
      </button>

      {state.message && <p role="status">{state.message}</p>}
    </form>
  );
}
