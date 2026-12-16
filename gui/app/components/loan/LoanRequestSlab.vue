<script setup lang="ts">
import type { RouteLocationGeneric } from "vue-router";

const props = withDefaults(
	defineProps<{
		loanRequest: LoanRequest;
		target?: string | RouteLocationGeneric;
		chevron?: boolean;
		perspective: "borrower" | "owner";
	}>(),
	{
		chevron: false,
	},
);

const { loanRequest, perspective } = toRefs(props);

const { firstImageName: itemImageName } = useItemFirstImage(
	() => unref(loanRequest).item,
);

const otherUser = computed(() =>
	props.perspective === "borrower"
		? unref(loanRequest).owner
		: unref(loanRequest).borrower,
);

const details = computed(() => {
	return (
		"Demandé " +
		(unref(perspective) === "owner" ? "par " : "à ") +
		unref(otherUser).name
	);
});

const stateLabel = computed(() => {
	switch (unref(loanRequest).state) {
		case 1:
			return "Demande en attente";
		case 3:
			return "Demande acceptée";
		default:
			return "";
	}
});
</script>

<template>
  <Slab
    :target="target"
    :chevron="chevron"
  >
    {{ loanRequest.item.name }}

    <template #icon>
      <ImageAndAvatar
        :image-name="itemImageName"
        :avatar="otherUser.avatar_seed"
      />
    </template>

    <template #sub>
			{{ details }}
    </template>

    <template #mini>
      {{ stateLabel }}
    </template>
  </Slab>
</template>
