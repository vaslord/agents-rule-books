# Module boundaries

- Group behavior around a business responsibility. Identify the owner of each decision and the interface other modules use. [Martin Fowler][contexts]
- Keep business rules independent of storage and transport details. Put external adapters behind interfaces owned by the core. [Microsoft][dependencies]
- For independent services, access another service’s data through its contract. Keep writes with the owning service. [Microsoft][ownership]

Sources reviewed 2026-12-24.

[contexts]: https://martinfowler.com/bliki/BoundedContext.html
[dependencies]: https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/common-web-application-architectures
[ownership]: https://learn.microsoft.com/en-us/dotnet/architecture/microservices/architect-microservice-container-applications/data-sovereignty-per-microservice
