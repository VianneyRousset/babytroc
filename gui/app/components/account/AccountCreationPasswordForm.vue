<script setup lang="ts">
import { OctagonAlert } from "@lucide/vue";

const props = defineProps<{
	loading?: boolean;
	disabled?: boolean;
}>();

const { loading, disabled } = toRefs(props);

const password = defineModel<string>("password", { default: "" });
const valid = defineModel<boolean>("valid");
const capToken = defineModel<string>("capToken", { default: "" });
const website = defineModel<string>("website", { default: "" });

const emit = defineEmits(["next"]);

const canSubmit = computed<boolean>(
	() =>
		unref(valid) === true &&
		unref(capToken) !== "" &&
		unref(website) === ""
);

const resetSignal = ref(0);

function bumpResetSignal() {
	resetSignal.value += 1;
}

defineExpose({ bumpResetSignal });

const next = () => unref(canSubmit) && emit("next");
</script>

<template>
  <section class="AccountCreationPasswordForm">

    <Honeypot v-model="website" />

    <CapWidget
      v-model="capToken"
      :reset-signal="resetSignal"
      :disabled="loading"
    />

    <AccountPasswordInput
      v-model:password="password"
      v-model:valid="valid"
      msg-placement="top"
      :tabindex="0"
      :disabled="loading || disabled"
      autofocus
      @next="next"
    />

    <TextButton
      aspect="flat"
      size="large"
      color="primary"
      :loading="loading"
      :disabled="!canSubmit || loading || disabled"
      @click="next"
    >
      Créer un compte
    </TextButton>
  </section>
</template>

<style scoped lang="scss">
.AccountCreationPasswordForm {
  @include flex-column;
  align-items: stretch;
  gap: 1em;
}

.CapWidget {
  margin-bottom: 2em;
}
</style>
