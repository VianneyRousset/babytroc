<script setup lang="ts">
definePageMeta({
	layout: "me",
	appBack: true,
	appTitle: "Demandes de prêts",
});

const {
	loans: requests,
	isLoading,
	error,
	loadMore,
} = useMeLoanRequests({ active: true });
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
        <ListEmpty v-else-if="!isLoading && requests?.length === 0">
          Aucune demande de prêt
        </ListEmpty>
        <SlabList v-else>
          <LoanRequestSlab
            v-for="request in requests"
            perspective="owner"
            :key="`request${request.id}`"
            :loan-request="request"
            :target="`/chats/${request.chat_id}`"
            chevron
          />
        </SlabList>
        <ListLoader v-if="isLoading" />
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
