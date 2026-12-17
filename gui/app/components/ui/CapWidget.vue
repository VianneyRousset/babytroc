<script setup lang="ts">
import { OctagonAlert } from "@lucide/vue";

const token = defineModel<string>();

const props = withDefaults(
	defineProps<{
		disabled?: boolean;
		resetSignal?: number | string;
	}>(),
	{
		disabled: false,
		resetSignal: 0,
	},
);

const { disabled, resetSignal } = toRefs(props);

const {
	cap: { apiUrl, siteKey },
} = useRuntimeConfig().public;

const _token = ref<string>("");

const configured = computed<boolean>(
	() => unref(apiUrl) !== "" && unref(siteKey) !== "",
);

const endpoint = computed(
	() => `${unref(apiUrl).replace(/\/$/, "")}/${unref(siteKey)}/`,
);

useHead({
	script: [
		{
			src: "https://cdn.jsdelivr.net/npm/cap-widget",
			key: "cap-widget-script",
			tagPosition: "bodyClose",
		},
	],
});

const el = useTemplateRef<CapWidgetElement>("el");

watchEffect(() => {
	token.value = (unref(disabled) || !unref(configured)) ? "" : unref(_token);
});

function onSolve(event: Event) {
	const detail = (event as CapSolveEvent).detail;
	_token.value = detail.token;
}

function onExpire() {
	_token.value = "";
}

onMounted(() => {
	const node = unref(el);
	if (node == null) return;
	node.addEventListener("solve", onSolve);
	node.addEventListener("expire", onExpire);
});

onBeforeUnmount(() => {
	const node = unref(el);
	if (node == null) return;
	node.removeEventListener("solve", onSolve);
	node.removeEventListener("expire", onExpire);
});

watch(resetSignal, () => {
	const node = unref(el);
	node?.reset?.();
});
</script>

<template>
  <div class="CapWidget">
    <cap-widget
      v-if="configured"
      ref="el"
      :data-cap-api-endpoint="endpoint"
      :disabled="disabled || undefined"
    />
    <PanelBanner
      v-else
      color="red"
      :icon="OctagonAlert"
    >
      Erreur. Captcha indisponible.
    </PanelBanner>
  </div>
</template>

<style scoped lang="scss">
.CapWidget {
  @include flex-row;
  justify-content: center;
}
</style>
