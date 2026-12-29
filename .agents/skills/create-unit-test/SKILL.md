---
name: create-unit-test
description: Write or fix a unit test of the API, which proves one rule of an entity in plain Python with the AAA pattern (arrange, act, assert), without database or HTTP. Use when the user asks for a unit test or AAA, and whenever an entity gets a rule. Not for routes, use cases or repositories (create-integration-test) or the tests of apps/web.
---

# Create a unit test

**Its job: prove one rule, alone.** It uses neither `client` nor `db`, and nothing is fake.
If it needs one of them, it is not about a rule: use `create-integration-test`.

It goes in `apps/api/tests/domain/test_<things>.py`, like the class it tests in `domain/`.
A new folder needs an empty `__init__.py`.

1. **List the cases before writing:** the rule says yes, the rule says no, and the edge,
   such as doing it twice or changing nothing. Each one is a test.
2. **Name it after the rule**, so that a failure explains itself:
   `test_an_account_is_linked_only_once`, not `test_link_error`.
3. **Write three parts with one blank line between them**, and no other blank line. That is
   how they are marked here, without `# Arrange` comments:

   ```python
   def test_an_account_is_linked_only_once() -> None:
       ana = User(email="ana@example.com", name="Ana", role=Role.REVIEWER)
       ana.link("user_of_ana")

       with pytest.raises(ForbiddenError):
           ana.link("someone_else")

       assert ana.identity_id == "user_of_ana"
   ```

   - **Arrange:** only what this case needs. What does not matter does not appear.
   - **Act:** one single action, the one in the name. A second one is another test.
   - **Assert:** the result. When the rule says no, also that nothing changed.
4. **For the same rule with several values, use `parametrize`**, with `ids` if a value does
   not explain itself. No `if` and no loop: a test with logic needs its own test.
5. **See it fail.** Break the rule in the entity, run it, and put the rule back. A test that
   never failed proves nothing.

Run it from `apps/api` with `uv run pytest tests/domain`. It does not need Docker.
