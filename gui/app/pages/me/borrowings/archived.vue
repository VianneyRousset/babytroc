<script setup lang="ts">
definePageMeta({
	layout: "me",
	appBack: true,
	appTitle: "Anciens emprunts",
});

const { loans, isLoading, error, loadMore, reset } = useMeBorrowings({
	active: false,
});
</script>

<template>
  <AppPage
    logged-in-only
    with-header
    :max-width="600"
    infinite-scroll
    :infinite-scroll-distance="1200"
    @more="loadMore"
  >

    <!-- Header bar (mobile only) -->
    <template #mobile-header-bar>
      <AppBack />
      <h1>Mes prêts</h1>
    </template>

    <!-- Header (desktop only) -->
    <template #desktop>
      <AppHeaderDesktop>
        <template #buttons-left>
          <AppBack />
        </template>
      </AppHeaderDesktop>
    </template>

    <!-- Main content -->
    <main>
      <Panel>
        <ListError v-if="error">
          Une erreur est survenue.
        </ListError>
        <ListEmpty v-else-if="!isLoading && loans?.length === 0">
          Aucun ancien emprunt
        </ListEmpty>
        <SlabList v-else>
          <LoanSlab
            v-for="loan in loans"
            :key="`loan${loan.id}`"
            :loan="loan"
            :target="`/explore/item/${loan.item.id}`"
            chevron
          />
        </SlabList>
        <ListLoader v-if="isLoading" />
        <TextButton @click="reset">Reset</TextButton>
      </Panel>
    </main>
  </AppPage>
</template>

<style scoped lang="scss">
main :deep(.content) {
  .SlabList {
    background: $bg-surface;
    border-radius: $radius-md;
    box-shadow: $shadow-sm;
    overflow: hidden;
  }
}
</style>
